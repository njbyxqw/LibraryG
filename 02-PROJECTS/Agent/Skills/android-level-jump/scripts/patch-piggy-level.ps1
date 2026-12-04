[CmdletBinding()]
param(
  [Parameter(Mandatory=$true)][string]$Source,
  [Parameter(Mandatory=$true)][string]$CryptoMaterialPath,
  [switch]$ReadOnly,
  [int]$ExpectedLevel=-1,
  [int]$TargetLevel=-1,
  [string]$Output
)
$ErrorActionPreference='Stop'
$sourcePath=(Resolve-Path -LiteralPath $Source).Path
$sourceBytes=[IO.File]::ReadAllBytes($sourcePath)
$sourceHash=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($sourceBytes)).ToLowerInvariant()
$material=Get-Content -Raw -LiteralPath $CryptoMaterialPath | ConvertFrom-Json
$aes=[Security.Cryptography.Aes]::Create()
try {
  $aes.Key=[Text.Encoding]::ASCII.GetBytes($material.key)
  $aes.IV=[Text.Encoding]::ASCII.GetBytes($material.iv)
  $aes.Mode='CBC'; $aes.Padding='PKCS7'
  $doc=[xml]::new()
  $doc.PreserveWhitespace=$true
  $doc.Load($sourcePath)
  $nodes=@($doc.SelectNodes('/map/string[@name="UserInfo_FIXK"]'))
  if($nodes.Count -ne 1){throw 'Expected exactly one UserInfo_FIXK string node'}
  $cipher=[Convert]::FromBase64String([Uri]::UnescapeDataString($nodes[0].InnerText))
  $plain=[Text.Encoding]::UTF8.GetString($aes.CreateDecryptor().TransformFinalBlock($cipher,0,$cipher.Length))
  $old=$plain | ConvertFrom-Json
  if($old.level -isnot [int] -and $old.level -isnot [long]){throw 'Expected integer level field'}
  if($ReadOnly){
    [ordered]@{level=$old.level;gold=$old.gold;energy=$old.energy;build=$old.build;source_sha256=$sourceHash} | ConvertTo-Json
    return
  }
  if($ExpectedLevel -lt 0 -or $old.level -ne $ExpectedLevel){throw 'Current level differs from ExpectedLevel'}
  if($TargetLevel -lt 1 -or $TargetLevel -eq $ExpectedLevel){throw 'TargetLevel must be positive and differ from ExpectedLevel'}
  if([string]::IsNullOrWhiteSpace($Output)){throw 'Output is required when generating a patch'}
  $dest=[IO.Path]::GetFullPath($Output)
  if($dest -eq $sourcePath){throw 'Output must differ from the source backup'}
  if(Test-Path -LiteralPath $dest){throw 'Output already exists; preserve it and use a new path'}
  if(-not [IO.Directory]::Exists([IO.Path]::GetDirectoryName($dest))){throw 'Create the batch output directory first'}
  $pattern='("level"\s*:\s*)'+[regex]::Escape([string]$ExpectedLevel)+'(?=\s*[,}])'
  if([regex]::Matches($plain,$pattern).Count -ne 1){throw 'Expected exactly one matching level field'}
  $updated=[regex]::Replace($plain,$pattern,'${1}'+[string]$TargetLevel)
  $new=$updated | ConvertFrom-Json
  if($new.level -ne $TargetLevel){throw 'Target level mismatch'}
  if(@($old.PSObject.Properties).Count -ne @($new.PSObject.Properties).Count){throw 'User field count changed'}
  foreach($p in $old.PSObject.Properties){
    if($p.Name -cne 'level' -and (ConvertTo-Json -Depth 100 -Compress $p.Value) -cne (ConvertTo-Json -Depth 100 -Compress $new.($p.Name))){throw "Unexpected user field change: $($p.Name)"}
  }
  $bytes=[Text.Encoding]::UTF8.GetBytes($updated)
  $encrypted=$aes.CreateEncryptor().TransformFinalBlock($bytes,0,$bytes.Length)
  $roundtrip=$aes.CreateDecryptor().TransformFinalBlock($encrypted,0,$encrypted.Length)
  if([Text.Encoding]::UTF8.GetString($roundtrip) -cne $updated){throw 'AES roundtrip mismatch'}
  $nodes[0].InnerText=[Uri]::EscapeDataString([Convert]::ToBase64String($encrypted))
  $memory=[IO.MemoryStream]::new()
  try {$doc.Save($memory);$patchBytes=$memory.ToArray()} finally {$memory.Dispose()}
  $check=[xml]::new()
  $check.PreserveWhitespace=$true
  $reader=[IO.MemoryStream]::new($patchBytes)
  try {$check.Load($reader)} finally {$reader.Dispose()}
  $original=[xml]::new()
  $original.PreserveWhitespace=$true
  $original.Load($sourcePath)
  $originalNodes=@($original.SelectNodes('/map/*'))
  if(@($check.SelectNodes('/map/*')).Count -ne $originalNodes.Count){throw 'Preference count changed'}
  for($i=0;$i -lt $originalNodes.Count;$i++){
    if($originalNodes[$i].GetAttribute('name') -ceq 'UserInfo_FIXK'){continue}
    if($originalNodes[$i].OuterXml -cne $check.SelectNodes('/map/*')[$i].OuterXml){throw 'Another preference node changed'}
  }
  $currentHash=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([IO.File]::ReadAllBytes($sourcePath))).ToLowerInvariant()
  if($currentHash -cne $sourceHash){throw 'Source backup changed during preparation'}
  $stream=[IO.File]::Open($dest,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
  try {$stream.Write($patchBytes,0,$patchBytes.Length)} finally {$stream.Dispose()}
  $outputHash=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($patchBytes)).ToLowerInvariant()
  [ordered]@{level_before=$ExpectedLevel;level_target=$TargetLevel;changed_fields=@('level');other_user_fields_unchanged=$true;other_preference_nodes_unchanged=$true;aes_roundtrip_passed=$true;source_sha256=$sourceHash;patch_sha256=$outputHash;device_written=$false} | ConvertTo-Json
} finally {$aes.Dispose()}
