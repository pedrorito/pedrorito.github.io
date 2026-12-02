"""projects.html, supervision.html and per-entry bib/<key>.bib. Imported at the end of make_samples.py (shares its state)."""
import os, collections
from __main__ import *          # P, J, CV, OUT, HOME, page_shell, chip_nav, plabel, projs, authors, fmt_date, L, E_, NA, on, fin, pubs_listed
from bibmini import parse

def period(d):
    if not d: return NA
    a, _, b = d.partition('/')
    return f'{fmt_date(a)} – {fmt_date(b) if b else "present"}'

# ---------- projects.html: projects.bib (status, dates) + order (funding amounts deliberately not shown) ----------
def proj_row(k):
    j = J[k]
    head = f'<span class="title">{E_(plabel(k))}</span>' + (f'<span class="authors">{L(j["title"])}</span>' if j.get('title') else '')
    det = ''.join(f'<p><strong>{lab}:</strong> {L(j[f])}</p>' for f, lab in
                  (('summary', 'Summary'), ('contribution', 'My contribution'), ('programme', 'Programme'), ('grantnumber', 'Grant')) if j.get(f))
    if det: head += f'<details><summary>Details</summary>{det}</details>'
    links = f'<a href="{E_(j["url"])}">Website</a>' if j.get('url') else ''   # no project->publications link (only publications->projects)
    return (f'      <tr id="{k}"><td class="c-title" data-label="Project">{head}</td>'
            f'<td class="c-small" data-label="Period">{period(j.get("date"))}</td>'
            f'<td class="c-venue" data-label="Funder">{L(j.get("funder")) or NA}</td>'
            f'<td class="c-small" data-label="Role">{L(j.get("role")) or NA}</td>'
            f'<td class="c-links" data-label="Links">{links or NA}</td></tr>')
def proj_table(hid, heading, keys):
    return f'''  <section class="pub-section" id="{hid}" aria-labelledby="h-{hid}">
    <h2 id="h-{hid}">{heading} <span class="count-pill">{len(keys)}</span></h2>
    <div class="table-wrap">
    <table class="data">
      <caption class="visually-hidden">{heading}</caption>
      <thead><tr><th scope="col">Project</th><th scope="col">Period</th><th scope="col">Funder</th><th scope="col">Role</th><th scope="col">Links</th></tr></thead>
      <tbody>
{chr(10).join(proj_row(k) for k in keys)}
      </tbody>
    </table>
    </div>
  </section>'''
body = (proj_table('ongoing', 'Ongoing projects', on) + '\n' + proj_table('finished', 'Finished projects', fin))
open(os.path.join(OUT, 'projects.html'), 'w').write(page_shell('Projects', 'projects.html', body, 'Research projects of Pedro Rito.', wide=True,
    sections=[('#ongoing', 'Ongoing', len(on)), ('#finished', 'Finished', len(fin))]))

# ---------- supervision.html: CV supervision.bib, only PhD/MSc (publications.yml `supervision.types`) ----------
# SUP (already filtered to the allowed types), SUP_TYPES, sup_type come from make_samples.py
def sup_names(e):   # supervisor first, then cosupervisors, in the order given in supervision.bib; Pedro highlighted
    names = [a for f in ('supervisor', 'cosupervisor') for a in clean(e.get(f, '')).split(' and ') if a.strip()]
    out = []
    for a in names:
        last, _, first = a.partition(', '); n = L(f'{first} {last}'.strip())
        out.append(f'<span class="me">{n}</span>' if last == 'Rito' and first.startswith('Pedro') else n)
    return '<br>'.join(out)
def sup_summary(e):   # thesis abstract as a toggle (same markup as the project details)
    return f'<details><summary>Summary</summary><p>{L(e["summary"])}</p></details>' if e.get('summary') else ''
def sup_row(e):
    chips = []
    for p in projs(e):
        j = J.get(p, {})
        lab, full = E_(plabel(p)), E_(clean(j.get('title', p)))
        if p in LISTED_PROJECTS:   # link only to projects that have a row on projects.html (no dead anchors)
            chips.append(f'<a class="badge project" data-project="{p}" href="projects.html#{p}" title="{full}">{lab}</a>')
        else:
            chips.append(f'<span class="badge project" data-project="{p}" title="{full}">{lab}</span>')
    t = L(e.get('title')); url = e.get('url')
    title = f'<a href="{E_(url)}">{t}</a>' if url else t
    return (f'      <tr id="{e["_key"]}"><td class="c-year" data-label="Period">{period(e.get("date"))}</td>'
            f'<td class="c-title" data-label="Title"><span class="title">{title}</span><span class="authors">{authors(e)}</span>{sup_summary(e)}</td>'
            f'<td class="c-small" data-label="Supervisors">{sup_names(e) or L(e.get("role", "")).title() or NA}</td>'
            f'<td class="c-venue" data-label="Institution">{L(e.get("institution") or e.get("funder")) or NA}</td>'
            f'<td class="c-small" data-label="Status">{L(e.get("status", "")).title() or NA}</td>'
            f'<td class="c-projects" data-label="Projects">{"<div class=\"badges\">" + "".join(chips) + "</div>" if chips else NA}</td></tr>')
def sup_table(hid, heading, entries):
    if not entries:
        return (f'  <section class="pub-section" id="{hid}" aria-labelledby="h-{hid}">\n    <h2 id="h-{hid}">{heading} <span class="count-pill">0</span></h2>\n'
                f'    <p class="muted">No entries yet (generated from <code>supervision.bib</code> in the CV repository).</p>\n  </section>')
    return f'''  <section class="pub-section" id="{hid}" aria-labelledby="h-{hid}">
    <h2 id="h-{hid}">{heading} <span class="count-pill">{len(entries)}</span></h2>
    <div class="table-wrap"><table class="data"><caption class="visually-hidden">{heading}</caption>
      <thead><tr><th scope="col">Period</th><th scope="col">Title &amp; student</th><th scope="col">Supervisors</th><th scope="col">Institution</th><th scope="col">Status</th><th scope="col">Projects</th></tr></thead>
      <tbody>
{chr(10).join(sup_row(e) for e in entries)}
      </tbody></table></div>
  </section>'''
G = [(t['id'], t['heading'], t['type']) for t in SUP_TYPES]
def sup_sortkey(e):   # ongoing first, then by completion date (newest first), then by start date; same rule as the CV
    a, _, b = (e.get('date') or '').partition('/')
    ongoing = not b.strip() or (e.get('status') or '').strip().lower() == 'ongoing'
    return (1 if ongoing else 0,) + date_key(e.get('date'))
by = {t: sorted([e for e in SUP.values() if sup_type(e) == t], key=sup_sortkey, reverse=True) for _, _, t in G}
body = ('\n'.join(sup_table(h, t, by[k]) for h, t, k in G))
open(os.path.join(OUT, 'supervision.html'), 'w').write(page_shell('Supervision', 'supervision.html', body, 'PhD and MSc theses supervised by Pedro Rito.', wide=True,
        sections=[(f'#{h}', t, len(by[k])) for h, t, k in G]))

# ---------- bib/<key>.bib: per-entry BibTeX re-emitted with STANDARD fields only ----------
# Never the raw CV files: custom fields (projects, award, pubstate, keywords, note, …) and % comments are dropped.
PUBLIC = ['author', 'title', 'journal', 'booktitle', 'publisher', 'volume', 'number', 'pages', 'eid', 'date', 'location', 'doi', 'url', 'eprint', 'eprinttype', 'eprintclass', 'issn', 'isbn']
os.makedirs(os.path.join(OUT, 'bib'), exist_ok=True)
for k in pubs_listed:
    e = P[k]; fs = ',\n'.join(f'  {f} = {{{e[f]}}}' for f in PUBLIC if e.get(f))
    open(os.path.join(OUT, 'bib', k + '.bib'), 'w').write(f'@{e["_type"]}{{{k},\n{fs}\n}}\n')
print('projects.html:', len(on), '+', len(fin), '| supervision.html entries:', len(SUP), 'of', len(SUP_ALL), '| bib files:', len(pubs_listed))
