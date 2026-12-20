#!/usr/bin/env python3
from __future__ import annotations
import csv
from pathlib import Path

from klose_profile import current_learner

ROOT=Path(__file__).resolve().parents[1]
K=ROOT/'anki'/'klose'
TP=K/'third_party_vocabulary'/'learner'
MASTER=K/'master'/'vocabulary_master.csv'
LEARNER=K/'learner'/'current.csv'
ADMISSION=K/'learner'/'learning_admission.csv'
CAND=TP/'stable_presentation_candidates.csv'
PLAN=TP/'stable_learning_admission_plan.csv'
REVIEWED=TP/'content_reviewed'
CORRECTIONS=TP/'content_corrections.csv'

MASTER_FIELDS=['NoteID','CanonicalWord','MatchKey','SenseLabel','Word','British','American','MeaningPrimary','MeaningRaw','FirstSource','FirstSourceBook','FirstGrade','FirstSemester','Sources','SourceBooks','Released','Tags']
LEARNER_FIELDS=['NoteID','LearnerProfile','LearnerLevel','PromptHint','ExampleSentence','ExampleTranslation','PresentationStatus','PresentationSource']
ADMISSION_FIELDS=['LearnerProfile','LearnerLevel','NoteID','Stage','Status','LearningTag','LearningOrder','Reason']

def read_csv(p):
    with p.open('r',encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))

def write_csv(p, fields, rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore',lineterminator='\n'); w.writeheader(); w.writerows(rows)

def main():
    profile, level = current_learner()
    candidates=read_csv(CAND)
    if not candidates or len({r['NoteID'] for r in candidates})!=len(candidates): raise SystemExit('Empty/duplicate candidates')
    reviewed=[]
    for p in sorted(REVIEWED.glob('batch_*.csv')): reviewed.extend(read_csv(p))
    content={r['NoteID']:dict(r) for r in reviewed}
    if len(content)!=len(reviewed) or set(content)!={r['NoteID'] for r in candidates}: raise SystemExit('Reviewed content coverage/uniqueness mismatch')
    corrections=read_csv(CORRECTIONS)
    if len({r['NoteID'] for r in corrections})!=len(corrections): raise SystemExit('Duplicate content correction NoteIDs')
    for c in corrections:
        nid=c['NoteID'].strip()
        if nid not in content: raise SystemExit(f'Content correction outside reviewed scope: {nid}')
        content[nid]['ExampleSentence']=c['ExampleSentence'].strip()
        content[nid]['ExampleTranslation']=c['ExampleTranslation'].strip()

    master=read_csv(MASTER); master_by={r['NoteID']:r for r in master}
    learner=read_csv(LEARNER); learner_by={r['NoteID']:r for r in learner}
    admission=read_csv(ADMISSION); adm_by={(r['LearnerProfile'],r['LearnerLevel'],r['NoteID']):r for r in admission}

    added_master=added_learner=0
    for c in candidates:
        nid=c['NoteID'].strip()
        if nid in master_by: raise SystemExit(f'New third-party Stable Note already exists in derived Master: {nid}')
        british=c.get('BritishCandidate','').strip() if c.get('BritishEvidenceStatus','').strip()=='consistent' else ''
        american=c.get('AmericanCandidate','').strip() if c.get('AmericanEvidenceStatus','').strip()=='consistent' else ''
        m={
            'NoteID':nid,'CanonicalWord':c['CanonicalWord'].strip(),'MatchKey':c['MatchKey'].strip(),'SenseLabel':c['SenseLabel'].strip(),
            'Word':c['CanonicalWord'].strip(),'British':british,'American':american,'MeaningPrimary':c['MeaningPrimary'].strip(),
            'MeaningRaw':c.get('DefinitionEvidence','').strip(),'FirstSource':'third-party-vocabulary','FirstSourceBook':'external-evidence-corpus',
            'FirstGrade':'','FirstSemester':'','Sources':'third-party-vocabulary','SourceBooks':'third-party-vocabulary::external-evidence-corpus',
            'Released':'no','Tags':f'learner::{profile}::level::{level} source::third-party-vocabulary provenance::external-unverified-edition'
        }
        master.append(m); master_by[nid]=m; added_master+=1
        if nid in learner_by: raise SystemExit(f'New third-party Stable Note already exists in learner current: {nid}')
        cr=content[nid]
        l={'NoteID':nid,'LearnerProfile':profile,'LearnerLevel':level,'PromptHint':'','ExampleSentence':cr['ExampleSentence'].strip(),
           'ExampleTranslation':cr['ExampleTranslation'].strip(),'PresentationStatus':'model-curated-pending-review','PresentationSource':'third-party-learner-content-v1'}
        learner.append(l); learner_by[nid]=l; added_learner+=1

    plan=read_csv(PLAN)
    if not plan or len({r['NoteID'] for r in plan})!=len(plan): raise SystemExit('Empty/duplicate admission plan')
    # Preserve the historical plan as evidence; derive today's positions from current curriculum.
    from klose_release_curriculum import current_curriculum_ordered_note_ids
    ordered, states=current_curriculum_ordered_note_ids()
    positions={nid:f"{i:06d}" for i,nid in enumerate(ordered,1)}
    changed_adm=0; new_adm=0
    for p in plan:
        key=(profile, level, p['NoteID'].strip())
        cur=adm_by.get(key); nid=key[2]
        stage,tag=states.get(nid,('stage::library',''))
        row={'LearnerProfile':key[0],'LearnerLevel':key[1],'NoteID':nid,'Stage':stage,
             'Status':'allowed' if nid in positions else 'held','LearningTag':tag,
             'LearningOrder':positions.get(nid,''),'Reason':cur.get('Reason','') if cur and nid in states and stage!='stage::third-party-primary' else 'resolved-third-party-learner-identity'}
        if cur is None:
            admission.append(row); adm_by[key]=row; new_adm+=1
        else:
            cur.update(row); changed_adm+=1
    # Reindexed current textbook notes not mentioned by the old TP plan must also move.
    for row in admission:
        nid=row['NoteID']
        if nid in positions:
            stage,tag=states[nid]
            row.update(Status='allowed',Stage=stage,LearningTag=tag,LearningOrder=positions[nid])
        else:
            row.update(Status='held',Stage='stage::library',LearningTag='',LearningOrder='')

    master.sort(key=lambda r:int(r['NoteID'][2:]))
    learner.sort(key=lambda r:int(r['NoteID'][2:]))
    admission.sort(key=lambda r:(r['LearnerProfile'],int(r['LearnerLevel']),int(r['NoteID'][2:])))
    write_csv(MASTER,MASTER_FIELDS,master); write_csv(LEARNER,LEARNER_FIELDS,learner); write_csv(ADMISSION,ADMISSION_FIELDS,admission)
    print(f'Third-party Stable learner materialized: master_added={added_master} learner_added={added_learner} corrections={len(corrections)} admission_new={new_adm} admission_promoted={changed_adm} plan={len(plan)}')

if __name__=='__main__': main()
