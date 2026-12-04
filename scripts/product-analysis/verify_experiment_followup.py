"""Replay the archived Royal Match experiment comparisons with Unicorn 2.1.4."""
import sys,json,itertools,struct,io,hashlib
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc,UC_ARCH_ARM,UC_ARCH_ARM64,UC_MODE_ARM,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC
from unicorn.arm64_const import UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_SP,UC_ARM64_REG_LR,UC_ARM64_REG_PC
KEYS={
 'GetSlbLevelChangeAbGroup':[226,227,203,204], 'GetThreeColorLevelsAbGroup':[257,258,235,236],'IsThreeColorAbEnabled':[257,258,235,236],
 'IsAgePopupV2Enabled':[116,117],'IsAncientAdventureHeistEnabled':[146,147,152,153],
 'IsButlersGiftMultiplierRewardAbEnabled':[79,80,128,129],'IsCorruptedDbFixEnabled':[],
 'IsExternalPaymentEnabled':[181,182,222,223],'IsPriceChange10MovesAbEnabled':[51,52],
 'IsSaveProgressReminderAbGroupEnabled':[59,60],'IsSaveProgressReminderAlternativeAbGroupEnabled':[59,60],
 'IsSingle4PackageAbEnabled':[243,244],'IsSkyRaceAndSpaceMissionEventsInLessRewardAb':[158,159,164,165]}
def vectors(keys):
    n=len(keys); base=(0,)*n;out={base}
    for i in range(n):
        for value in range(12):out.add(base[:i]+(value,)+base[i+1:])
    for i,j in itertools.combinations(range(n),2):
        for a,b in itertools.product((1,2,3,4,5,7,10),repeat=2):
            v=list(base);v[i]=a;v[j]=b;out.add(tuple(v))
    if n>=3:out.update(itertools.product((0,2,5),repeat=n))
    return sorted(out)
def run(abi,native,methods,android_rva):
    arm=abi=='arm'; raw=native.read_bytes();elf=ELFFile(io.BytesIO(raw));uc=Uc(UC_ARCH_ARM if arm else UC_ARCH_ARM64,UC_MODE_ARM if arm else UC_MODE_LITTLE_ENDIAN)
    segs=[s for s in elf.iter_segments() if s['p_type']=='PT_LOAD']
    size=max(s['p_vaddr']+s['p_memsz'] for s in segs)
    uc.mem_map(0,(size+4095)&~4095)
    for s in segs:uc.mem_write(s['p_vaddr'],s.data())
    stack=0x10000000;this=stack+0x100;end=stack+0x1000;uc.mem_map(stack,0x20000)
    r0,r1,sp,lr,pc=(UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC) if arm else (UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_SP,UC_ARM64_REG_LR,UC_ARM64_REG_PC)
    wrapper=methods['AbTestHelper.get_Item']
    lookup=int(next(a[1:] for _,o,a in wrapper['instructions'] if o=='b' and a.startswith('#0x')),16) if arm else int(wrapper['rva'],16)
    def intercept(addr,callback):
        def hook(machine,address,size,user):
            result=callback()
            if result is not None:machine.reg_write(r0,result)
            machine.reg_write(pc,machine.reg_read(lr))
        uc.hook_add(UC_HOOK_CODE,hook,begin=addr,end=addr)
    intercept(lookup,lambda:groups.get(uc.reg_read(r1),0))
    intercept(android_rva,lambda:android)
    if arm:
        init=int(next(a[1:] for _,o,a in wrapper['instructions'] if o=='bl' and a.startswith('#')),16)
        intercept(init,lambda:None)
    def invoke(addr,arg):
        uc.reg_write(sp,stack+0x1f000);uc.reg_write(lr,end);uc.reg_write(r0,arg)
        uc.emu_start(addr,end,count=2500)
        if uc.reg_read(pc)!=end:raise ValueError(('unfinished',hex(addr),hex(uc.reg_read(pc))))
        return uc.reg_read(r0)&0xffffffff
    results={}
    for n,keys in KEYS.items():
        addr=int(methods['AbTestHelper.'+n]['rva'],16);records=[]
        platform=(1,0) if 'Reminder' in n else (1,)
        for values in vectors(keys):
            groups=dict(zip(keys,values))
            for android in platform:
                for disabled in ((0,1) if n=='IsCorruptedDbFixEnabled' else (0,)):
                    uc.mem_write(this+(0x18 if arm else 0x30),bytes([disabled]))
                    records.append([list(values),android,disabled,invoke(addr,this)])
        results[n]={'keys':keys,'runs':records}
    results['unlockLevels']=[invoke(int(methods['SuperBoosterManager.GetUnlockLevelForAbGroup']['rva'],16),v) for v in range(12)]
    return results

def main(evidence_path):
    from packages import file_hash,read
    from product_mechanics import ROOT
    doc=read(evidence_path)
    for version,label,result_index in zip(doc['versions'],('previous','current'),(3,4)):
        src=doc[label]
        sample=doc['left' if label=='previous' else 'right']
        inputs=ROOT/str(version)/'01-Decoded/package-index'/sample/'mechanism-inputs'
        native=inputs/'libil2cpp.so'
        if file_hash(native)!=src['binary'] or file_hash(inputs/'global-metadata.dat')!=src['metadata']:
            raise ValueError('样本与记录不符')
        result=run('arm' if 'armeabi' in src['abi'] else 'arm64',native,src['methods'],int(src['device_platform_getter'],16))
        assert result['unlockLevels']==src['unlockLevels']
        for item in doc['items']:
            if item['kind']!='values':continue
            expected=[row[:3]+[row[result_index]] for row in item['runs']]
            assert result[item['name']]['runs']==expected,item['name']
        print(version, doc['total'], 'paired inputs checked')
if __name__=='__main__':
    main(Path(sys.argv[1]))
