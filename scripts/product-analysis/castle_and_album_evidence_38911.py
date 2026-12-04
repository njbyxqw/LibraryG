"""Verify the Castle run and the separate historical, prepared Holiday Collection sample."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image

LG = Path(__file__).resolve().parents[2]
RUNTIME = LG / '06-PRODUCT-ASSETS/RoyalMatch/38911/05-Runtime'
CASTLE = RUNTIME / '20261201-device2-castle'
ALBUM = RUNTIME / '20261104-device1-cards'
SOURCE = '31cdc1f3150ecbf912d9d02fdaefc18bbf2682f0eb7b35c7fe74a61e601a3899'
FRAMES = """lv7-home lv8-opening lv8-hammer-selected lv8-hammer-after lv8-home garden-done
nightmare-skip main9-preview main9-opening lv9-home profile-tutorial main10-preview main10-opening
lv10-win lv10-home castle-final-build castle-final-unclaimed castle-chest-rewards castle-complete-settled
after-castle-continue throne-unlock-dialog throne-arrival throne-tasks main11-prelevel main11-tutorial
main11-opening main11-first-hit main11-hammer-selected main11-hammer-hit""".split()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def castle():
    install = read(CASTLE / 'install.json')
    finish = read(CASTLE / 'castle-finish-identity.json')
    assert install['original_sha256'] == finish['source'] == SOURCE
    assert install['installed'] == finish['installed'] and len(finish['installed']) == 3
    frames = {}
    for tag in FRAMES:
        meta = CASTLE / (tag + '.json')
        png = CASTLE / (tag + '.png')
        sample = read(meta)
        with Image.open(png) as image:
            assert image.size == tuple(sample['width_height']) == (900, 1600)
            image.verify()
        assert sample['instance'] == 2 and sample['version'] == '38911'
        assert any('com.dreamgames.royalmatch/' in s for s in sample['focus'])
        assert digest(png) == sample['image_sha256']
        frames[tag] = dict(at=sample['at'], png_sha256=digest(png), json_sha256=digest(meta))
    return dict(source=SOURCE, installed=finish['installed'], frames=frames,
                install_record=digest(CASTLE / 'install.json'),
                final_record=digest(CASTLE / 'castle-finish-identity.json'))


def album():
    rows = []
    for tag in ['before', 'claim13', 'claim14', 'claim15']:
        meta = ALBUM / (tag + '.json')
        png = ALBUM / (tag + '.png')
        data = read(meta)
        table = {r['Id']: r['Value'] for r in data['table']}
        kv = {r['Key']: r['Value'] for r in data['kv']}
        cfg = json.loads(table['CollectionConfig'])
        assert (kv['Level'], table['ServerEventId'], table['CollectionConfigVersion'], cfg['seasonId']) == ('553', '21', '333', 16)
        with Image.open(png) as image:
            image.verify()
        set_coins = sum(r['a'] for r in cfg['setRewards'][0]['rewards'] if r['t'] == 'C')
        last_set = cfg['setRewards'][0]['rewards'][-1]
        grand = sum(r['a'] for r in cfg['grandPrize'][0]['r'] if r['t'] == 'C')
        assert (set_coins, last_set, grand) == (3750, {'a':1500,'t':'C'}, 10000)
        rows.append(dict(sample=tag, at=data['time'], coins=int(kv['Coins']),
                         meta_sha256=digest(meta), png_sha256=digest(png)))
    balances = [r['coins'] for r in rows]
    assert balances == [2232, 4482, 5982, 15982]
    assert balances[2]-balances[1] == last_set['a'] and balances[3]-balances[2] == grand
    assert balances[-1]-balances[0] == set_coins + grand
    return dict(prepared_missing_cards=131, event=21, season=16, config=333, level=553,
                set_coins=set_coins, grand_coins=grand, samples=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    result = dict(script_sha256=digest(Path(__file__)), castle=castle(), prepared_album=album())
    with args.out.open('x', encoding='utf-8', newline='\n') as out:
        json.dump(result, out, indent=2, sort_keys=True, ensure_ascii=False)
        out.write('\n')
