"""Keep working web references outside issued heating reports.

ČSN links remain in the report. Other web references are archived locally;
legal reference names remain as plain text. Local image links are untouched.
"""
from pathlib import Path
import re

SOURCE_ARCHIVE = Path(__file__).with_name('topeni_zdroje.md')
_LINK_START = re.compile(r'(?<!!)\[([^\]\n]+)\]\((<?https?://)')


def web_links(text):
    """Yield spans and destinations, including URLs with balanced parentheses."""
    offset=0
    while match:=_LINK_START.search(text,offset):
        start=match.end()-len(match[2])
        angle=text[start]=='<'
        depth=1
        pos=start+1 if angle else start
        while pos<len(text):
            char=text[pos]
            if char=='\\':
                pos+=2
                continue
            if angle:
                if char=='>' and text[pos+1:pos+2]==')':
                    yield match.start(),pos+2,match[1],text[start+1:pos]
                    offset=pos+2
                    break
            else:
                if char=='(':depth+=1
                elif char==')':depth-=1
                if depth==0:
                    yield match.start(),pos+1,match[1],text[start:pos]
                    offset=pos+1
                    break
            pos+=1
        else:
            offset=match.end()


def clean_external_references(text, document='Vytápění a chlazení', archive=SOURCE_ARCHIVE):
    links=list(web_links(text))
    external=[link for link in links if 'čsn' not in link[2].lower()]
    if external:
        archive=Path(archive)
        previous=archive.read_text() if archive.exists() else (
            '# Vytápění a chlazení – pracovní zdroje\n\n'
            'Interní seznam podkladů a internetových odkazů. '
            'Není součástí vydávané technické zprávy ani jejích příloh. '
            'Zachovává i dřívější podklady pro pozdější dohledání; '
            'jejich uvedení neznamená potvrzení aktuálního návrhu.\n')
        known={url for _,_,_,url in web_links(previous)}
        additions=[]
        for _,_,label,url in external:
            if url not in known:
                additions.append(f'- [{label}](<{url}>)')
                known.add(url)
        if additions:
            archive.parent.mkdir(exist_ok=True,parents=True)
            archive.write_text(previous.rstrip()+f'\n\n## {document}\n\n'+'\n'.join(additions)+'\n')
        for start,end,label,_ in reversed(external):
            # Keep statutory citations without publishing third-party web links.
            legal=bool(re.match(r'(NV\b|Nařízení\b|Vyhlášk|Zákon\b|§)',label,re.I))
            text=text[:start]+(label if legal else '')+text[end:]
    lines=[]
    for line in text.splitlines():
        if not line.strip(' \t.,;:–-'):
            if not line.strip():lines.append('')
            continue
        if line.startswith('Podklady pro kompatibilitu:'):
            continue
        line=re.sub(r'\s+([,.;:])',r'\1',line)
        # Removing a citation after a finished sentence can leave its comma or
        # closing full stop behind. Only normalize punctuation clusters; decimal
        # points and catalogue identifiers remain untouched.
        line=re.sub(r'[.,;]{2,}', '.', line)
        line=re.sub(r'^[.,;]+\s*', '', line)
        lines.append(line.rstrip())
    text='\n'.join(lines).strip()+'\n'
    text=re.sub(r'(?m)^#{1,6} Podklady\s*\n(?=\s*(?:#{1,6} |\Z))','',text)
    return re.sub(r'\n{3,}','\n\n',text).rstrip()+'\n'


def write_report(path, text):
    path=Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(clean_external_references(text,path.stem),encoding='utf-8')
    return path
