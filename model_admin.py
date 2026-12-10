"""Local administrator CLI. No remotely exposed training controls."""
import argparse, json, os, shutil, tempfile
from pathlib import Path
from neural import MODEL_PATH

def status():
    root=MODEL_PATH.parent
    report=root/'last_report.json'
    try: metrics=json.loads(report.read_text(encoding='utf-8'))
    except (OSError,ValueError): metrics=None
    return {'active':MODEL_PATH.is_file(),'previous':(root/'previous.pt').is_file(),'last_report':metrics}

def rollback():
    # Linux lock shared with auto_train.sh; stop any manually launched trainer first.
    import fcntl
    root=MODEL_PATH.parent; root.mkdir(parents=True,exist_ok=True)
    with (root/'train.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        source=root/'previous.pt'
        if not source.is_file(): raise RuntimeError('No previous checkpoint')
        from neural import load_model
        load_model(source)
        fd,name=tempfile.mkstemp(dir=root,suffix='.pt'); os.close(fd)
        try:
            shutil.copyfile(source,name); os.replace(name,MODEL_PATH)
        finally: Path(name).unlink(missing_ok=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('command',choices=['status','rollback']); a=p.parse_args()
    if a.command=='rollback': rollback()
    print(json.dumps(status(),indent=2,ensure_ascii=False))
