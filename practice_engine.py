"""Question-level source practice. Never infer correctness from a self-check."""
import json,re,unicodedata
from pathlib import Path

ROOT=Path(__file__).parent
OPEN_SECTIONS={
    (1,3):('The source supplies no word bank or semantic constraint. Many nouns fit.', ['I used a noun in the gap.','The completed sentence makes sense.']),
    (2,1):('Several demonstratives or possessives fit without a shared scene.', ['My word agrees with the noun or verb.','I can explain the distance or ownership I intend.']),
    (2,3):('The bank permits different distances or ownership for several sentences.', ['My choice fits the singular or plural structure.','I can explain the place, distance or ownership.']),
    (3,1):('The instruction asks for suitable adjectives; many answers are valid.', ['I used an adjective to describe the noun.','The description makes sense in the sentence.']),
    (3,5):('Many adjective–noun combinations in the bank are natural.', ['My adjective can describe the noun I selected.','I can give a natural example using that combination.']),
    (4,2):('Connectors can express different reasonable relationships in this story.', ['My connector joins the clauses grammatically.','The reason, contrast, sequence or result fits the story.']),
    (21,3):('The source explicitly allows more than one modal answer.', ['My modal expresses the intended ability, advice, possibility or obligation.','The words after it have the required grammatical form.'])
}
def normalize(value):
    value=unicodedata.normalize('NFKC',value).casefold().replace('’',"'")
    contractions={"isn't":"is not","aren't":"are not","wasn't":"was not","weren't":"were not","hasn't":"has not","haven't":"have not","hadn't":"had not","won't":"will not","i'm":"i am","we're":"we are","you're":"you are","they're":"they are","i've":"i have","we've":"we have","you've":"you have","they've":"they have","i'll":"i will","we'll":"we will","you'll":"you will","they'll":"they will","he'll":"he will","she'll":"she will"}
    contractions.update({"don't":"do not","doesn't":"does not","didn't":"did not","can't":"cannot","couldn't":"could not","mustn't":"must not","needn't":"need not","shouldn't":"should not","wouldn't":"would not"})
    for short,long in contractions.items():value=re.sub(r'\b'+re.escape(short)+r'\b',long,value)
    value=re.sub(r'\bcan not\b','cannot',value)
    value=re.sub(r'\s*/\s*',' / ',value)
    value=re.sub(r'\b([ap])\.?m\.?',lambda m:m[1]+'m',value)
    value=value.replace(',',' ')
    return re.sub(r'\s+',' ',value.strip().rstrip('.!?'))

def grade(question,answer):
    if not question.get('answers'): return None
    if question.get('grading_mode')=='word_set':
        words=lambda x:set(re.findall(r"[a-z]+",normalize(x)))-{'and'}
        return any(words(answer)==words(a) for a in question['answers'])
    def variants(value):
        value=normalize(value)
        choices={value}
        for contraction,expansions in [(r"\b(he|she|it|that|there|who|what)'s\b",['is','has']), (r"\b(i|you|he|she|it|we|they)'d\b",['had','would'])]:
            choices={re.sub(contraction,lambda m:m[1]+' '+expansion,v) for v in choices for expansion in expansions}
        return choices
    return bool(variants(answer) & {v for a in question['answers'] for v in variants(a)})

def build_book():
    source=json.loads((ROOT/'workbook_data.json').read_text(encoding='utf-8'))['topics']
    keys=json.loads((ROOT/'practice_keys.json').read_text(encoding='utf-8'))
    context=json.loads((ROOT/'practice_context.json').read_text(encoding='utf-8'))
    topics=[]
    for ti,topic in enumerate(source):
        sections=[]
        for si,section in enumerate(topic['sections']):
            blocks=[{'type':'instruction','text':x,'source_id':None} for x in context.get(f'T{ti+1:02}-S{si+1:02}',[]) if x not in section['items'] and x!=section['title']]; questions=[];seen=set()
            for ii,text in enumerate(section['items']):
                ident=f'T{ti+1:02}-S{si+1:02}-I{ii+1:03}'
                key=keys.get(ident,{})
                if text in ('Top of Form','Bottom of Form'):
                    blocks.append({'type':'source_duplicate','text':text,'source_id':ident});continue
                next_heading=None
                tail=re.search(r'(Story\s+\d+:\s*[^\n]+)$',text)
                if tail and tail.start()>80:
                    next_heading=tail.group(1);text=text[:tail.start()].rstrip()
                signature=re.sub(r'^Story\s+\d+:[^\n]*\n','',text).strip()
                if signature in seen:
                    blocks.append({'type':'source_duplicate','text':text,'source_id':ident});continue
                seen.add(signature)
                if (ti,si)==(19,3) and ii>=13 or (ti,si)==(20,4) and ii>=12:
                    blocks.append({'type':'moved_theory','text':text,'source_id':ident})
                    continue
                # Preserve every source string, including headings and supplied examples.
                instruction=bool(re.match(r'^(Instructions?:|Underline all|Select the correct|Choose the correct|Fill in the blanks|Find and correct|Rewrite |Rearrange |Turn |Use the given|Use this,|Write the noun|Complete the sentences|Sl No\.|Column A|Base Form|Noun \||Story \d+:|Example:|\(Answer:|Meaning:|Sentence:|Question:|Words:|[0-9]+\. Jumbled Sentences)',text,re.I))
                if (ti,si)==(3,1) and ii<7:instruction=True
                if re.match(r'^(Write the sentences|Each sentence|There is one word|Use the prompts|Work with a partner|There is a mistake in each|wh-"|Convert the following|The story should|Each story|Read the following|Top of Form|Bottom of Form|Conversion Based on Tenses|What happened in 1900)',text,re.I):instruction=True
                if len(text)<100 and re.match(r'^\d+\.?\s+(Negative Sentences|Forming Questions|Fill in the Blanks|Error Correction|Multiple Choice|Write a Short Story|Rearrange the Words|Find and Correct the Mistakes|Complete the Stories)$',text,re.I):instruction=True
                if text.startswith('Words:') and '/' in text:instruction=False
                if (ti,si)==(2,5) and ii in (0,2):instruction=True
                if (ti,si)==(6,4) and (ii==0 or ii>=6):instruction=True
                if (ti,si)==(20,2) and ii==0:instruction=True
                if (ti,si)==(20,3) and ii==2:instruction=True
                reference=ti in (4,22,23)
                if reference and ti==4 and re.search(r'\|\s*\|\s*$',text): reference=False
                if (ti,si)==(19,3) and ii in (2,3,4,6,7,8,10,11,12):
                    blocks.append({'type':'reference','text':text,'source_id':ident})
                    if ii not in (4,8,12):continue
                    text='Create WH questions based on the story above. Ask about different details, and give an answer supported by the story.'
                    ident += '-response'
                if (ti,si)==(5,4):
                    blocks.append({'type':'source_duplicate' if ii else 'instruction','text':text,'source_id':ident})
                    if ii:continue
                    for wi,word in enumerate(['on','at','in','since','until']):
                        q={'id':ident+f'-W{wi+1}','text':f'Write one sentence using “{word}” as a preposition of time.','kind':'writing','options':[],'answers':[],'note':'One response for each of the five words requested by the source.','rubric':['I used the given preposition for a time relationship.','My sentence has a clear meaning.'],'key_status':'self_review'}
                        questions.append(q);blocks.append({'type':'question','question':q,'source_id':ident})
                    continue
                if instruction or reference:
                    blocks.append({'text':text,'type':'reference' if reference else 'instruction','source_id':ident})
                    continue
                options=[]
                choice=re.search(r'\(([^()]+/[^()]+)\)',text)
                allow_options=bool(re.search(r'choice|choose',section['title'],re.I)) or ti in (0,1,2,3,5,6)
                if choice and allow_options and not re.search(r'story|stories|jumbled|rearrange',section['title'],re.I): options=list(dict.fromkeys(x.strip() for x in choice.group(1).split('/')))
                if (ti,si)==(1,5): options=['there','their']
                if (ti,si)==(21,4):options=['Active','Passive']
                match='match' in section['title'].lower() and '|' in text
                if match:
                    options=list(dict.fromkeys(x.split('|')[-1].strip() for x in section['items'][1:] if '|' in x))
                kind='matching' if match else ('choice' if options else 'writing')
                if ti==4:
                    kind='forms'
                open_task=bool(re.search(r'own|describ|writing|conversation|answer.*question|write.*story|WH Questions from',section['title'],re.I))
                policy=OPEN_SECTIONS.get((ti+1,si+1))
                if re.search(r'jumbled|rearrange|sentence formation',section['title'],re.I):
                    policy=('More than one word order can be natural, especially for time and place phrases. This is a self-review task.', ['I used the supplied words and the requested tense.','My subject and verb agree.','My word order forms a clear sentence; I did not add a different meaning.'])
                if ti==21 and re.search(r'rewrite',section['title'],re.I):
                    policy=('Passive and active rewrites can have different natural wording; the source also allows an optional by-phrase.', ['I retained the original tense, action and affected person or thing.','The new subject agrees with the verb.','If I omitted an agent, the intended meaning is still clear.'])
                if ti==6 and si>=5:
                    policy=('The source provides no diagram; several spatial descriptions can fit.', ['My preposition describes a plausible position or direction.','My choice stays consistent with the rest of the story.'])
                if policy and not key:
                    key={'status':'self_review','note':policy[0],'rubric':policy[1]}
                q={'id':ident,'text':text,'kind':kind,'options':options,'answers':key.get('answers',[]),'note':key.get('note',''),
                   'grading_mode':key.get('grading_mode','exact'),
                   'rubric':key.get('rubric',['I followed the activity instruction.','My response uses the chapter rule and keeps the intended meaning.','I checked spelling or listened back and revised any mistakes.']),
                   'key_status':key.get('status','self_review' if open_task else 'review_required')}
                if key.get('display_prompt'):
                    q['source_text']=text
                    q['text']=key['display_prompt']
                    q['source_correction']=True
                if key.get('options'):q['options']=key['options']
                if match:
                    cells=[x.strip() for x in text.split('|')]
                    q['source_text']=text
                    q['text']=cells[1] if len(cells)==3 else cells[0]
                if (ti,si)==(11,5) and ii==0:
                    parts=re.split(r'(?=2\. Words:)',text)
                    for pi,part in enumerate(parts):
                        sub=dict(q,id=ident+f'-P{pi+1}',text=part,key_status='self_review')
                        questions.append(sub);blocks.append({'type':'question','question':sub,'source_id':ident})
                elif ti==4:
                    blocks.append({'type':'reference','text':text,'source_id':ident})
                    for suffix,label in [('past','Past form'),('participle','Past participle')]:
                        sub=dict(q,id=ident+'-'+suffix,text=text.split('|')[0].strip()+' — '+label,kind='writing')
                        k=keys.get(sub['id'],{});sub.update(answers=k.get('answers',[]),key_status=k.get('status','review_required'),note=k.get('note',''))
                        questions.append(sub);blocks.append({'type':'question','question':sub,'source_id':ident})
                elif len(re.findall(r'_{2,}|…{2,}',text))>1 and (len(text)>250 or re.search(r'story|stories|appropriate form',section['title'],re.I) or ti==20):
                    blocks.append({'type':'reference','text':text,'source_id':ident})
                    for bi,m in enumerate(re.finditer(r'_{2,}|…{2,}',text)):
                        sub=dict(q,id=ident+f'-B{bi+1:02}',text=f'Blank {bi+1}: …'+text[max(0,m.start()-65):min(len(text),m.end()+55)]+'…',kind='writing',options=[],answers=[])
                        sub.update(gap_number=bi+1,gap_before='…'+text[max(0,m.start()-65):m.start()],gap_after=text[m.end():min(len(text),m.end()+55)]+'…')
                        k=keys.get(sub['id'],{});sub.update(answers=k.get('answers',[]),key_status=k.get('status',q['key_status']),note=k.get('note',q['note']))
                        questions.append(sub);blocks.append({'type':'question','question':sub,'source_id':ident})
                else:
                    questions.append(q);blocks.append({'type':'question','question':q,'source_id':ident})
                if next_heading:blocks.append({'type':'instruction','text':next_heading,'source_id':ident})
            # Reference-only chapters retain their source material and a clearly labelled application.
            if not questions:
                q={'id':f'T{ti+1:02}-S{si+1:02}-application','text':'Use this source reference in an original sentence, then explain your word choice.','kind':'writing','options':[],'answers':[], 'note':'App-added application; the source reference is shown above.','rubric':['My sentence uses a source word or expression accurately.','I explained what it means in this context.'],'key_status':'self_review'}
                questions.append(q);blocks.append({'type':'question','question':q,'source_id':None})
            sections.append({'title':section['title'],'instruction':section['instruction'],'blocks':blocks,'questions':questions})
        theory=[]
        if ti==20:theory=source[19]['sections'][3]['items'][13:]
        if ti==21:theory=source[20]['sections'][4]['items'][12:]
        topics.append({'title':topic['topic'],'source_pages':topic['source_pages'],'sections':sections,'source_theory':theory})
    for topic in topics:
        for section in topic['sections']:
            # Source instructions remain available, but repeated copies do not
            # compete with the question controls. No source content is deleted.
            title=re.sub(r'^\d+\.\s*','',section['title'])
            title=title.replace('Error CorrectionFind and correct the mistakes in the following sentences.','Error correction')
            section['display_title']=title
            seen_instructions=set()
            for block in section['blocks']:
                if block['type']=='instruction':
                    text=block['text'].strip()
                    if text in seen_instructions or text==section['title']:
                        block['type']='source_duplicate'
                    seen_instructions.add(text)
            for q in section['questions']:
                key=keys.get(q['id'],{})
                q['key_source']=('open-ended review' if q['key_status']=='self_review' else
                    key.get('key_source','proposed grammar key' if q['answers'] else 'unresolved'))
                q['reviewer']=key.get('reviewer','AI grammar review; human verification not supplied' if q['answers'] else '')
                q['rule']=key.get('rule','')
                q['display_text']=q['text']
                if q['options']:
                    def without_repeated_options(match):
                        return '' if set(x.strip() for x in match[1].split('/'))==set(q['options']) else match[0]
                    q['display_text']=re.sub(r'\(([^()]+/[^()]+)\)',without_repeated_options,q['text'])
                default_rubric=['I followed the activity instruction.','My response uses the chapter rule and keeps the intended meaning.','I checked spelling or listened back and revised any mistakes.']
                if q['key_status']=='self_review' and q['rubric']==default_rubric:
                    if q['options']:
                        q['rubric']=['My choice fits the sentence grammatically.','I can explain the meaning my choice gives the sentence.']
                    elif topic['title']=='WH Questions':
                        if 'Conversation' in section['title']:
                            q['rubric']=['I answered the question with a specific detail.','My sentence is understandable when I read it or listen back.']
                        else:q['rubric']=['My WH word asks for the intended information.','My question has the right word order and can be answered from the prompt.']
                    elif 'Describing' in section['title']:
                        q['rubric']=['I used adjectives to describe the requested person, place or thing.','My description gives specific details in complete sentences.']
                    elif 'short story' in section['title'].lower():
                        q['rubric']=['I used every word in the source list.','My past-tense sentences tell events in a clear order.']
                    elif 'Answer the questions' in section['title']:
                        q['rubric']=[f'I used {topic["title"].lower()} in my answer.','I answered the question with a personal detail and a suitable time expression.']
                    else:q['rubric']=['I used the given word or expression in a complete sentence.','Its meaning fits my sentence; I checked my wording or listened back.']
                if q.get('answers') and topic['title'] in {'Simple Future Tense','Future Continuous Tense','Future Perfect Tense','Future Perfect Continuous Tense'}:
                    # The source explicitly teaches will/shall. Accept shall for
                    # first-person subjects, without changing second/third person.
                    extra=[]
                    for answer in q['answers']:
                        if re.match(r'^(I|We) will\b',answer,re.I):extra.append(re.sub(r'\bwill\b','shall',answer,count=1,flags=re.I))
                        elif re.match(r'^Will (I|we)\b',answer,re.I):extra.append(re.sub(r'^Will','Shall',answer,flags=re.I))
                        elif answer.startswith('will ') and re.search(r'\b(?:I|We|we)\s*(?:\([^()]*\))?\s*_{2}',q['text']):extra.append(answer.replace('will ','shall ',1))
                    q['answers']=list(dict.fromkeys(q['answers']+extra))
    return topics

BOOK=build_book()
