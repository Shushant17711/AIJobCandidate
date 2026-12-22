# AIJobCandidate

Give it a job description and a stack of resumes. It ranks the candidates and shows why each one landed where they did: which required skills matched, which are missing, and how the score adds up.

![Ranked candidates with their scores and matched skills](docs/results.png)

It uses spaCy and scikit-learn rather than a language model, so there's no API key, resumes stay on your machine, and the same input always gives the same score.

## It knows what a skill is

Skill names are full of traps. *Java* is inside *JavaScript*, *Go* is inside *Django*, and "go", "excel" and "spring" are ordinary words. This screener handles all three:

- **Names are matched whole.** A JavaScript developer gets no credit for Java.
- **Ordinary words need context.** "Python, Go, Rust" lists a language. "Go the extra mile" doesn't.
- **Specific skills count towards general ones, never the reverse.** PostgreSQL earns 80% of the credit for SQL, but SQL earns nothing for PostgreSQL. These links are a plain list in [`implied_skills.json`](data/implied_skills.json).

I checked it against 3,569 sentences from real job postings, in which [people had marked every skill](https://github.com/kris927b/SkillSpan):

| | Before | Now |
|---|---|---|
| Skills it reported that nobody had marked | 373 | **185** |
| Share of its reports that people had marked too | 61% | **73%** |
| Marked skills from its list that it found | 100% | 97% |

It gives up 3% of real mentions to halve the false ones. Some of the remaining "false" reports are real skills the annotators skipped, such as Java in a job title. [The benchmark](benchmarks/skill_detection.py) takes a few seconds to run.

## Try it

You need Python and Node.js. It was last tested on Python 3.13.

```bash
git clone https://github.com/Shushant17711/AIJobCandidate.git
cd AIJobCandidate
python -m venv venv && source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_md
```

**In the browser.** Start the API, then the interface in a second terminal, and open <http://localhost:3000>:

```bash
python run_api.py
```
```bash
cd frontend && npm install && npm run dev
```

**From the command line,** with the sample resumes in the repo:

```bash
python -m src.main -r data/sample_resumes/*.txt -j data/sample_job_description.txt
```

Resumes can be PDF, DOCX or TXT. It needs at least three, since it's built to compare candidates rather than judge one alone.

## How the score works

| Part | Weight | What it checks |
|---|---|---|
| Skills | 40% | Skills in the resume against the ones the job asks for, matched as whole names |
| Keywords | 40% | Important terms from the job description, compared word by word |
| Similarity | 20% | TF-IDF similarity between the two texts |

A candidate with every required skill gets 10 extra points. Skills the job stresses count for more, and the matcher picks up hints of proficiency such as "expert in" or "familiar with".

The skill list is a plain file, [`skills.json`](data/skills.json), with 319 skills in 16 groups. Add to it if your field isn't covered.

## Limits

- Scores compare candidates for one job. They aren't percentages of fit, and a strong candidate can score 48.
- It reads words, not ability. Someone who describes the right experience in unusual terms will rank too low, so use it to decide the reading order and not whom to reject.
- It can't tell alternatives from requirements. "Django, Flask or Node.js" counts as three skills to have.
- The benchmark measures finding skills, not whether the final ranking picks good people. Nobody has tested that.
- Scanned PDFs without a text layer can't be read.

Deployment notes for Docker, nginx and gunicorn are in [DEPLOYMENT.md](DEPLOYMENT.md).

[MIT](LICENSE)
