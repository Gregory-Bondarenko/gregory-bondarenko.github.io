"""Run after tools/build-en.py to refresh both resumes and llms.txt."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://gregory-bondarenko.ru/"
GIT = "https://github.com/Gregory-Bondarenko"


def build(en):
    def tr(ru, english):
        return english if en else ru

    folder = ROOT / ("en" if en else "")
    html = (folder / "index.html").read_text(encoding="utf-8")
    page = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)[1])
    person = page["mainEntity"]
    mentions = page["mentions"]
    assert page["inLanguage"] == tr("ru", "en")
    basics = dict(name=person["name"], label="Data Analyst / Product Analyst",
                  summary=person["description"], url=page["url"],
                  email=person["email"].removeprefix("mailto:"),
                  location=dict(city=person["address"]["addressLocality"], countryCode="RU"),
                  profiles=[dict(network="GitHub", username="Gregory-Bondarenko", url=GIT),
                            dict(network="ORCID", username=person["identifier"]["value"],
                                 url=person["identifier"]["url"])])
    resume = dict(basics=basics, work=[], certificates=[], publications=[], projects=[])
    pdf = SITE + tr("cv.pdf", "cv-en.pdf")
    lines = ["# " + basics["name"], "", "## " + basics["label"], "",
             basics["location"]["city"] + " · " + basics["email"], "",
             f'[{tr("Сайт","Website")}]({page["url"]}) · [PDF]({pdf}) · [GitHub]({GIT}) · [ORCID]({person["identifier"]["url"]})',
             "", basics["summary"], "", "## " + tr("Опыт работы", "Experience")]
    for org in [person["worksFor"]] + [m for m in mentions if m["@type"] == "Organization" and "employee" in m]:
        job = org["employee"]
        item = dict(name=org["name"], position=job["roleName"], startDate=job["startDate"],
                    summary=job["description"])
        if "endDate" in job:
            item["endDate"] = job["endDate"]
        resume["work"].append(item)
        lines += ["", f'### {item["name"]} — {item["position"]}', "",
                  item["startDate"] + " — " + item.get("endDate", tr("настоящее время", "present")),
                  "", item["summary"]]
    groups = [
        (tr("Аналитика", "Analytics"), [tr("Продуктовая аналитика","Product analytics"), "AdTech", tr("Воронки","Funnels"), tr("Статистика","Statistics"), "A/B testing"]),
        ("SQL & Big Data", ["SQL", "PostgreSQL", "ClickHouse", "Hive", "PySpark", "Hadoop", "ETL"]),
        ("Python & ML", ["Python", "pandas", "NumPy", "scikit-learn", "CatBoost", "NLP", "Feature Store"]),
        ("BI", ["Power BI", "Superset", "Plotly", "Matplotlib", "Seaborn"]),
        ("LLM", ["Claude Code", "Cursor", "MCP", "Ollama", "RAG"])]
    resume["skills"] = [dict(name=k, keywords=v) for k,v in groups]
    lines += ["", "## " + tr("Навыки", "Skills"), ""] + [f'- **{k}** — {", ".join(v)}' for k,v in groups]
    lines += ["", "## " + tr("Избранные проекты", "Selected projects"), ""]
    for name, repo, description in [
        ("TableBench", "tablebench", tr("Сравнение времени выполнения и расхода памяти при обработке табличных данных", "Runtime and memory benchmarks for tabular data processing")),
        ("Cities Never Sleep", "cities-never-sleep", tr("Ночная освещённость 1 118 городов России по спутниковым данным VIIRS за 2012–2024 годы", "Nighttime lights in 1,118 Russian cities using VIIRS satellite data from 2012 to 2024")),
        ("Changellenge Cup IT", "changellenge-cup_it-mts", tr("Командный проект МТС по оценке высоты зданий. Аналитик и PM, 4-е место команды", "MTS building height estimation challenge. Data analyst and PM on the fourth-place team")),
        (tr("Альфа-Будущее","Alfa Future"), "alfa-hack-2026", tr("Командный прототип кредитного кабинета предпринимателя", "Team prototype of a credit dashboard for entrepreneurs")),
        ("SQL", "Educational-projects/tree/main/shop-sql-practice", tr("Учебный проект на PostgreSQL. Воронка интернет-магазина, когорты и RFM", "PostgreSQL coursework on an e-commerce funnel, cohorts and RFM analysis"))]:
        url = GIT + "/" + repo
        resume["projects"].append(dict(name=name, url=url, description=description))
        lines.append(f"- [{name}]({url}) — {description}")
    edu = dict(institution=person["alumniOf"]["name"], area=tr("Прикладная информатика","Applied Informatics"),
               studyType=tr("Бакалавриат","Bachelor’s program"), startDate="2023", endDate="2027")
    resume["education"] = [edu]
    lines += ["", "## " + tr("Образование", "Education"), "",
              f'{edu["institution"]} · {edu["studyType"]} · {edu["area"]} · 2023–2027',
              "", "### " + tr("Школы и сертификаты", "Schools and certificates"), ""]
    for c in person["hasCredential"]:
        issuer = " / ".join(o["name"] for o in c["recognizedBy"])
        resume["certificates"].append(dict(name=c["name"], issuer=issuer))
        lines.append(f'- {c["name"]} — {issuer}')
    resume["awards"] = [dict(title=person["award"], date="2026", awarder="Changellenge")]
    lines += ["", "## " + tr("Чемпионаты и хакатоны","Competitions and hackathons"), "", "- " + person["award"]]
    resume["events"] = []
    for e in mentions:
        if e["@type"] == "Event" and e["name"] != "Changellenge Cup IT":
            resume["events"].append(dict(name=e["name"], year=e["startDate"], description=e["description"]))
            lines.append(f'- {e["startDate"]} · {e["name"]} — {e["description"]}')
    lines += ["", "## " + tr("Научные публикации", "Publications"), ""]
    for a in mentions:
        if a["@type"] != "ScholarlyArticle":
            continue
        src = a["isPartOf"]
        authors = [basics["name"] if x.get("@id") == person["@id"] else x["name"] for x in a["author"]]
        publisher = src.get("isPartOf",src)["name"]
        info = ("№ " + src["issueNumber"] + ", DOI " + a["identifier"]["value"]
                if "issueNumber" in src else "ISBN " + src["isbn"])
        summary = f'{info}, {tr("с.", "pp.")} {a["pageStart"]}–{a["pageEnd"]}'
        pub = dict(name=a["name"], publisher=publisher, releaseDate=a["datePublished"], authors=authors, summary=summary)
        title = a["name"]
        if "url" in a:
            pub["url"] = a["url"]
            title = f'[{title}]({a["url"]})'
        resume["publications"].append(pub)
        lines += [f'- {title} — {publisher}, {a["datePublished"]}, {summary}.  ', '  ' + ", ".join(authors)]
    resume["languages"] = [dict(language=k, fluency=v) for k,v in [(tr("Русский","Russian"),tr("Родной","Native")), (tr("Английский","English"),"B1–B2"), (tr("Турецкий","Turkish"),"A1")]]
    lines += ["", "## " + tr("Языки", "Languages"), "", " · ".join(f'{x["language"]} ({x["fluency"]})' for x in resume["languages"])]
    (folder / "resume.json").write_text(json.dumps(resume, ensure_ascii=False, indent=2)+"\n", encoding="utf-8", newline="\n")
    (folder / "resume.md").write_text("\n".join(lines)+"\n", encoding="utf-8", newline="\n")
    return basics


if __name__ == "__main__":
    ru, en = build(False), build(True)
    lines = [f'# {ru["name"]} / {en["name"]}', "", "> " + ru["summary"] + ". " + en["summary"] + ".", ""]
    for label, base, pdf in [("Русский", SITE, "cv.pdf"), ("English", SITE+"en/", "cv-en.pdf")]:
        lines += ["## " + label, "", f"- [Profile]({base})", f"- [Resume in Markdown]({base}resume.md)",
                  f"- [JSON Resume]({base}resume.json)", f"- [PDF]({SITE}{pdf})", ""]
    lines += ["## Profiles and research", "", f"- [GitHub]({GIT})", f"- [ORCID]({en['profiles'][1]['url']})",
              f"- [TableBench]({GIT}/tablebench)", f"- [Cities Never Sleep]({GIT}/cities-never-sleep)"]
    (ROOT / "llms.txt").write_text("\n".join(lines)+"\n", encoding="utf-8", newline="\n")
