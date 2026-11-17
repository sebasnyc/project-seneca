"""Deterministic local review scheduling and reviewed syllabus drafts."""
from datetime import datetime,timedelta,timezone
from copy import deepcopy
import json,re
from .workspace_core import text

INTERVALS=(1,3,7,14,30,60)


def instant(value=None):
    value=datetime.now(timezone.utc) if value is None else value
    if not isinstance(value,datetime) or value.tzinfo is None:raise ValueError('Use a timezone-aware date.')
    return value.astimezone(timezone.utc)


def schedule(previous,match,now=None):
    now=instant(now);previous=previous if isinstance(previous,dict) else {}
    step=previous.get('step',0)
    if type(step) is not int or not 0<=step<=len(INTERVALS):step=0
    due=now+timedelta(days=INTERVALS[min(step,len(INTERVALS)-1)]) if match else now+timedelta(minutes=10)
    return {'step':min(step+1,len(INTERVALS)) if match else 0,'due':due.isoformat(),'last':now.isoformat()}


def seed_reviews(data):
    if isinstance(data.get('reviews'),dict):return
    data['reviews']={}
    for attempt in data.get('attempts',[]):
        try:
            when=instant(datetime.fromisoformat(attempt['when']));key=attempt['deck']+':'+str(attempt['item'])
            data['reviews'][key]=schedule(data['reviews'].get(key),attempt['match'],when)
        except (KeyError,TypeError,ValueError):continue


def review_queue(data,now=None,limit=10):
    now=instant(now)
    if type(limit) is not int or not 1<=limit<=50:raise ValueError('Choose 1–50 reviews.')
    seed_reviews(data);rows=[]
    for deck in data.get('decks',[]):
        for index,item in enumerate(deck['items']):
            saved=data['reviews'].get(deck['id']+':'+str(index));due=None
            if saved:
                try:due=instant(datetime.fromisoformat(saved['due']))
                except (KeyError,TypeError,ValueError):pass
            if due is not None and due>now:continue
            rows.append({'deck':deck['id'],'index':index,'name':deck['name'],'prompt':item.get('question',item.get('front','')),
                         'due':due.isoformat() if due else None,'new':due is None})
    today=now.astimezone().date();seen_today=set()
    for a in data.get('attempts',[]):
        try:
            if datetime.fromisoformat(a['when']).astimezone().date()==today:seen_today.add((a['deck'],a['item']))
        except (ValueError,TypeError,KeyError):pass
    slots=max(0,limit-len(seen_today))
    # Overdue reviews come before unseen cards. One bounded queue across decks.
    rows.sort(key=lambda row:(row['new'],row['due'] or '',row['name'],row['index']))
    chosen=[]
    for row in rows:
        if (row['deck'],row['index']) not in seen_today:
            if slots<=0:continue
            slots-=1
        chosen.append(row)
        if len(chosen)>=limit:break
    return chosen


def parse_syllabus(raw):
    if not isinstance(raw,str) or len(raw)>100000:raise ValueError('Use a syllabus plan of at most 100,000 characters.')
    raw=raw.strip()
    if raw.startswith('```'):raw=re.sub(r'^```(?:json)?\s*|\s*```$','',raw)
    try:value=json.loads(raw)
    except (ValueError,RecursionError):raise ValueError('Use JSON with subject, topics and assignments.') from None
    if not isinstance(value,dict):raise ValueError('Use a JSON object.')
    name=text(value.get('subject'),80);topics=value.get('topics',[]);tasks=value.get('assignments',[])
    if not isinstance(topics,list) or len(topics)>80 or not isinstance(tasks,list) or len(tasks)>100:raise ValueError('Use at most 80 topics and 100 assignments.')
    topics=[text(t,120) for t in topics]
    if len(set(t.casefold() for t in topics))!=len(topics):raise ValueError('Remove duplicate topics.')
    clean=[]
    for task in tasks:
        if not isinstance(task,dict):raise ValueError('Each assignment must be an object.')
        title=text(task.get('name'));due=task.get('due');minutes=task.get('minutes',60);topic=task.get('topic')
        if type(minutes) is not int or not 5<=minutes<=600:raise ValueError('Assignment estimates must be 5–600 minutes.')
        if topic is not None and topic not in topics:raise ValueError('Each assignment topic must match a listed topic or be null.')
        if due is not None:
            try:due=instant(datetime.fromisoformat(due)).isoformat()
            except (ValueError,TypeError):raise ValueError('Review each deadline: use a full ISO date/time with timezone, or null when unknown.') from None
        clean.append({'name':title,'due':due,'minutes':minutes,'topic':topic})
    if not topics and not clean:raise ValueError('Add at least one topic or assignment.')
    return {'subject':name,'topics':topics,'assignments':clean}


def import_syllabus(model,plan):
    # Validate everything and stage on a copy so Cancel/failure cannot add half a course.
    from .workspace_core import Workspace
    plan=parse_syllabus(json.dumps(plan));staged=Workspace(model.data);subject=staged.add_subject(plan['subject'])
    topics={name:staged.add_topic(subject['id'],name)['id'] for name in plan['topics']}
    unscheduled=[]
    for task in plan['assignments']:
        if task['due'] is None:
            pending=deepcopy(task);pending['topic']=topics.get(task['topic']);unscheduled.append(pending);continue
        staged.add_task(task['name'],task['due'],task['minutes'],subject['id'],topics.get(task['topic']))
    subject['unscheduled']=unscheduled
    model.data=staged.data
    return subject
