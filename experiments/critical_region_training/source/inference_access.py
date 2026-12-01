from pathlib import Path
import os,sys,re

def install_strict_inference_guard():
    def audit(event,args):
        if event!='open' or not args or not isinstance(args[0],(str,bytes,os.PathLike)):return
        p=os.path.abspath(os.fsdecode(args[0])).replace('\\','/').lower()
        mode=args[1] if len(args)>1 else None
        flags=args[2] if len(args)>2 and isinstance(args[2],int) else 0
        writing=(isinstance(mode,str) and any(x in mode for x in 'wax+')) or bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
        parts=p.split('/')
        protected=any(re.fullmatch(r'(?:\d+_)?(?:targets|numerical_qualification)',x) for x in parts)
        if not writing and protected:raise PermissionError('STRICT_INFERENCE_REFERENCE_ACCESS_FORBIDDEN')
    sys.addaudithook(audit)
