"""Decision for route A with international students from Step 1 (docs/criteria_route_a_total.md, T4 to T6).

    python -m study_program_intelligence.joint.route_a_total_rank        # after joint.route_a_total

The seven checked programmes go through the unchanged version 2 decision (joint.frame2); the four unchecked ones get the
best-case test of the amendment. Outputs: data/interim/joint_a_total/, results/joint_v2_route_a_total/.
"""
import itertools
import shutil
import warnings

import numpy as np
import pandas as pd

from . import demand as DM
from . import frame2 as F
from .common import REPO
from .route_a_total import OUT_T as O

warnings.simplefilter("ignore")
RES = REPO / "results" / "joint_v2_route_a_total"
w0 = F.OUT


def main() -> None:
    keys=['IT-Sicherheit | BA','A160 elektrotechnik | BA','A279 Systems Engineering | BA','A342 Business Analytics & Data Science | BA','A227 Computational Engineering Science | BA','E235 Embedded Systems | BA','E221 Robotik und Automatisierung | BA']
    D=pd.concat([pd.read_csv(w0/'demand.csv'),pd.read_csv(w0/'emerging_demand.csv')]); D=D[D.key.isin(keys)]; assert len(D)==7
    D.to_csv(O/'demand.csv',index=False)
    pd.DataFrame({'key':keys,'status':'checked'}).to_csv(O/'walk.csv',index=False)
    R=F.ref_figures(); reg=F.registry(); F.ref_figures=lambda:R
    # best case of the four unchecked
    new={'N332 Elektromobilität | BA':(332,{'263':.5,'252':.3,'261':.2}),'N187 Wirtschaftsingenieurwesen Elektrotechnik | BA':(187,{'273':.6,'263':.4}),
         'N368 Informations- und Elektrotechnik | BA':(368,{'263':.6,'434':.4}),'N438 Mechatronische Systeme | MA':(438,{'261':.6,'263':.4})}
    j=pd.read_csv(w0/'jobs_occupations.csv',dtype={'kldb3':str}).set_index('kldb3'); ch=(j.demand_2035/j.demand_base-1)*100
    N,_=DM.demand(pd.DataFrame([{'key':k,'level':k[-2:],'a candidate':v[0],'status':'checked'} for k,v in new.items()])); N=DM.horizon(N).set_index('key')
    Di=D.set_index('key'); L=F.labour_values(Di); C=F.evaluate(R,keys,reg,Di,L,dict(F.BASE)).set_index('key'); ok=C[C.passes==True]
    W=pd.Series(F.WEIGHTS); rows=[]
    for r in range(0,5):
      for s in itertools.combinations(new,r):
        c=pd.concat([ok,pd.DataFrame([{'key':k,'passes':True,'demand value':N.at[k,'new to OTH 2032'],'labour value':sum(ch[g]*x for g,x in new[k][1].items()),'overlap mean':.8,'N mean':20.,'X mean':0.,
            'offers within 150 km (full-time)':N.at[k,'within 150 km without part-time'],'south gap':np.nan} for k in s]).set_index('key')]) if s else ok
        b,f=F.rank(c.assign(passes=True).reset_index(names='key'),dict(F.BASE),np.random.default_rng(F.SEED))
        rows.append({'added':'; '.join(s) or 'none','first':b.index[0],'score':b.iloc[0],'second':b.index[1],'second score':b.iloc[1],'best added':max([b[k] for k in s],default=np.nan),'IT-Sicherheit first in draws':f.get('IT-Sicherheit | BA',0),'Embedded first':f.get('E235 Embedded Systems | BA',0),'added first':sum(f.get(k,0) for k in s)})
    B=pd.DataFrame(rows); B.to_csv(O/'best_case.csv',index=False); print(B.round(3).to_string())
    print({k:round(sum(ch[g]*x for g,x in v[1].items()),2) for k,v in new.items()})
    F.OUT=O; F.RESULTS2=RES; F.main()
    for f in ('list.csv','best_case.csv'): shutil.copy(O/f,RES/f)


if __name__ == "__main__":
    main()
