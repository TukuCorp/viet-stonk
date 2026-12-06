"""Build a markdown transcript file from the cleaned text + ffprobe-free metadata."""
import sys
from pathlib import Path

clean = Path(sys.argv[1]).read_text(encoding="utf-8")
out = Path(sys.argv[2])

header = """# When Agents Manage your portfolio with Andrew Ang | Markus Academy | Ep. 170

| | |
|---|---|
| Channel | Markus' Academy |
| Guest | Andrew Ang (interviewed by Markus Brunnermeier) |
| Published | 2026-12-03 |
| Duration | 39:04 |
| URL | https://youtu.be/e7MgOS07ZKY |
| Source | YouTube auto-generated English captions (`en-orig`), cleaned of rolling duplicates |
| Words | ~6,000 |

**Note on accuracy:** no human-written subtitles exist for this video, so this comes from
YouTube's ASR. Names and technical terms are often mangled. Known likely corrections:

- "Andrew Ng" -> **Andrew Ang** (per the video title; the factor-investing book is his)
- "All Tech" / "Altridge" -> the guest's company name, ASR is unsure of the spelling
- "Martin Gale curse" / "Martin girl curse" / "smart and go curse" -> one term, spoken once clearly and mangled each later time
- "productive descent" -> **productive dissent**
- "Kimy 3" -> a model name; "dated G GPT" -> a point-in-time LLM from the literature
- "[clears throat]" markers are left in place as they appear in the captions

---

"""

out.write_text(header + clean, encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size} bytes)")
