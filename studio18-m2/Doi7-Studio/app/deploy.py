"""Run the same game module as the HTML, under Node's read-only permissions."""
import json
from pathlib import Path
import platform
import shutil
import subprocess
from build import B, GAME, atomic, read, sha

def assignments(out):
    plan=json.loads(read(out/'checks/triage.json'))
    tests,owners=plan['T08'],plan['M09']
    rows=[]
    for case,topic in [('credit','credits'),('save','restore'),('frames','walking')]:
        rows.append(dict(case=case,test=tests[topic],owner=owners[case]))
    if ({r['test'] for r in rows}!={'recount','roundtrip','frames'} or
        {r['owner'] for r in rows}!={'combat','interface','motion'}):
        raise RuntimeError('T08 và M09 chưa phân công đủ ba ca kiểm tra.')
    return rows


def route_failure(out,error,stage):
    # Preserve the actual leads' choices. An uncategorized failure goes to all
    # relevant owners, never to a guessed single assignee.
    rows=assignments(out)
    detail=str(error)
    for name in ['Loi-game.txt','Loi-cau-truc.txt']:
        if (out/name).is_file():
            detail+='\n'+read(out/name)[:3000]
    terms={'credit':('credit','recount','respawn','first kill','seal','damage',' xp','drop','tái sinh'),
           'save':('save','restore','slot','roundtrip','round-trip','interface','layout','giao diện','lưu'),
           'frames':('motion','move','walking','pose','frame','animation','skeleton','chuyển động')}
    found=[r for r in rows if any(t in detail.lower() for t in terms[r['case']])]
    routed=found or rows
    atomic(out/'checks/repair-routing.json',json.dumps(dict(stage=stage,detail=detail[:3000],tickets=routed),ensure_ascii=False,indent=2))
    for r in routed:
        print('Cần sửa | ca',r['case'],'| kiểm tra',r['test'],'| phụ trách',r['owner'],flush=True)


def job_test(out,node):
    # Only a staffed run needs T08 and M09. The packaged game stays testable
    # without a local inference run.
    rows=assignments(out)
    try:
        data=test(out,node,out)
        evidence={'recount':data['mapLayouts']==100 and data['boundarySlots']==data['loot']['rolls']==13200,
                  'roundtrip':data['saveSizeAtEnd']>data['saveSizeAtStart']>0 and data['endingCombinations']==1024,
                  'frames':data['moved']==13200 and len(set(data['walkKinds']))==12 and data['poseFrames']>0}
        for row in rows:
            row['passed']=evidence[row['test']]
        atomic(out/'checks/test-routing.json',json.dumps(rows,indent=2))
        failures=[r['test'] for r in rows if not r['passed']]
        if failures:
            raise RuntimeError('Thiếu bằng chứng kiểm thử '+', '.join(failures))
        return data
    except Exception as exc:
        route_failure(out,exc,'game-test')
        raise


def test(out, node, game_dir, campaign=False):
    checks=out/'checks'
    checks.mkdir(exist_ok=True)
    module=game_dir/'checks/base.cjs'
    game=game_dir/GAME
    meta=json.loads(read(game_dir/'checks/production.json'))
    if sha(module)!=meta['baseSHA256'] or sha(game)!=meta['gameSHA256']:
        raise RuntimeError('Bản dựng hoặc mã kiểm tra đã thay đổi.')
    verify=[str(node),'--permission','--allow-fs-read='+str(B),'--disable-proto=throw',
            '--max-old-space-size=512',str(B/'external/verify.cjs'),str(game)]
    prescan=subprocess.run(verify,cwd=out,capture_output=True,timeout=180)
    if prescan.returncode:
        atomic(out/'Loi-cau-truc.txt',prescan.stderr.decode('utf-8',errors='replace')[:8000])
        raise RuntimeError('Mã giao diện chưa đạt. Xem Loi-cau-truc.txt.')
    atomic(checks/'source-audit.json',json.dumps(json.loads(prescan.stdout),ensure_ascii=False,indent=1))
    if game_dir!=out:
        shutil.copyfile(module,checks/'base.cjs')
    shutil.copyfile(B/'simulate.cjs',out/'simulate.cjs')
    command=[str(node),'--permission','--allow-fs-read='+str(out),
             '--disable-proto=throw','--max-old-space-size=512',str(out/'simulate.cjs')]
    if campaign:
        command.append('--campaign')
    print('Thử toàn bộ bản đồ và ba mức khó.','Chạy chiến dịch 100 ải.' if campaign else '',flush=True)
    results=subprocess.run(command,cwd=out,capture_output=True,timeout=1800 if campaign else 600)
    if results.returncode:
        atomic(out/'Loi-game.txt',results.stderr.decode('utf-8',errors='replace')[:8000])
        raise RuntimeError('Kiểm thử không đạt. Xem Loi-game.txt.')
    data=json.loads(results.stdout)
    regression=B/'checks/g1-regression.cjs'
    if regression.is_file():
        shutil.copyfile(regression,checks/'g1-regression.cjs')
        regression_cmd=[str(node),'--permission','--allow-fs-read='+str(out),'--disable-proto=throw','--max-old-space-size=512',str(checks/'g1-regression.cjs')]
        regression_run=subprocess.run(regression_cmd,cwd=out,capture_output=True,timeout=120)
        atomic(checks/'G1-regression.json',regression_run.stdout.decode('utf-8',errors='replace'))
        if regression_run.returncode:
            atomic(out/'Loi-G1.txt',regression_run.stderr.decode('utf8',errors='replace')[:8000])
            raise RuntimeError('Kiểm thử hồi quy G1 không đạt.')
        data['g1Regression']=json.loads(regression_run.stdout)
    atomic(checks/'play.json', json.dumps(data,ensure_ascii=False,indent=1))
    attempts=data['runs']
    if (data['mapLayouts']!=100 or data['boundarySlots']!=13200 or data['bosses']!=10 or
        data['chapters']!=10 or len(set(data['spells']))<20 or data['castTrials']<50 or
        data['moved']!=13200 or data['roster']['skillSequences']!=132 or
        data['comboTrials']<30 or len(set(data['combos']))!=10 or
        data['progression']['level']!=50 or data['progression']['ranks']!=[50]*4 or
        data['loot']['rolls']!=13200 or not 0<data['loot']['both']<data['loot']['herbs']<data['loot']['orbs'] or
        data['checks']<=0 or len(attempts)<3 or
        {r['difficulty'] for r in attempts[:3] if r['completed']>=1} != {'easy','normal','hard'} or
        (campaign and not any(r['completed']==100 and r['ending'] for r in attempts))):
        raise RuntimeError('Kết quả kiểm thử chưa đủ. Xem checks/play.json.')
    receipt=dict(version=17,platform=platform.system(),architecture=platform.machine(),
                 campaign=campaign,source='bundled' if game_dir!=out else 'local',
                 checks=data['checks'],layouts=data['mapLayouts'],spawnSlots=data['boundarySlots'],
                 bosses=data['bosses'],moved=data['moved'],roster=data['roster'],castTrials=data['castTrials'],
                 comboTrials=data['comboTrials'],combos=data['combos'],progression=data['progression'],loot=data['loot'],
                 runs=[{k:r[k] for k in ('difficulty','completed','deaths','ending')} for r in attempts],
                 **meta)
    atomic(out/'Kiem-thu-game.json',json.dumps(receipt,ensure_ascii=False,indent=2))
    shutil.copyfile(B/'export17.cjs',out/'export17.cjs')
    result=subprocess.run(command[:5]+[str(out/'export17.cjs')],cwd=out,capture_output=True,timeout=60,check=True)
    world=json.loads(result.stdout)
    if world.get('format')!='avalon-17' or len(world['maps'])!=100 or any(len(m['units'])!=132 for m in world['maps']):
        raise RuntimeError('Tệp thế giới chưa có đủ quái trên mỗi bản đồ.')
    atomic(out/'THE-GIOI.json',result.stdout.decode('utf-8'))
    print('PLAYTEST',json.dumps(receipt,separators=(',',':')),flush=True)
    return data
