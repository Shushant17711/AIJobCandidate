# AIJobCandidate

Give it a job description and a stack of resumes. It ranks the candidates and shows why each one landed where they did: which required skills matched, which are missing, and how the score adds up.

![Ranked candidates with their scores and matched skills](docs/results.png)

It uses spaCy and scikit-learn rather than a language model, so there's no API key, resumes stay on your machine, and the same input always gives the same score.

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

**From the command line:**

```bash
python -m src.main -r alice.pdf bob.docx chen.txt -j job.txt -o results.csv
```

Resumes can be PDF, DOCX or TXT. It needs at least three, since it's built to compare candidates rather than judge one alone.

## How the score works

| Part | Weight | What it checks |
|---|---|---|
| Skills | 40% | Skills in the resume against the ones the job asks for |
| Keywords | 40% | Important terms from the job description |
| Similarity | 20% | TF-IDF similarity between the two texts |

A candidate with every required skill gets 10 extra points. Skills the job stresses count for more, and the matcher picks up hints of proficiency such as "expert in" or "familiar with".

The skill list is a plain file, [`skills.json`](data/skills.json), with 332 entries in 16 groups. Add to it if your field isn't covered.

## Limits

- Scores compare candidates for one job. They aren't percentages of fit, and a strong candidate can score 48.
- It reads words, not ability. Someone who describes the right experience in unusual terms will rank too low, so use it to decide the reading order and not whom to reject.
- Scanned PDFs without a text layer can't be read.

Deployment notes for Docker, nginx and gunicorn are in [DEPLOYMENT.md](DEPLOYMENT.md).

[MIT](LICENSE)
