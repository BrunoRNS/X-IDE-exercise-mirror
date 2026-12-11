# `.xide` archive metadata

Every `.xide` file is a ZIP with **exactly one entry**, `statement.pdf`. Its **ZIP comment**
is the UTF-8 JSON described here. It is not a second ZIP member and it is not PDF metadata.

- Schema: [`schema/xide-exercise.schema.json`](../schema/xide-exercise.schema.json)
- Builder and validator: [`scripts/xide_metadata.py`](../scripts/xide_metadata.py)
- Full valid example: [`docs/metadata.example.json`](metadata.example.json)

```sh
.venv/bin/python scripts/xide_metadata.py --example       # print the canonical example
.venv/bin/python scripts/xide_metadata.py --validate F    # validate a JSON file
.venv/bin/python scripts/verify_artifacts.py              # verify packages + catalogue
```

## Required content (all text in English)

| Requirement | Where |
| --- | --- |
| Problem name | `problem.title` |
| Big-O (`n1`, `logn`, `n`, `nlogn`, `ne2`, `ne3`) | `problem.bigo` |
| Maximum time per language (`timeMax`), integer ms, min 1000 | `problem.limits[].timeMs` |
| Solution example, exactly one per language (10) | `problem.exampleCodes` |
| AI/learner recommendation, problem-specific | `problem.recommentation` |
| Input/output examples (optional, rights-gated) | `problem.examples` |
| Exercise-specific subtasks | `project.subtasks` |
| AI tutor instructions | `project.aiInstructions` |
| OBI attribution + rights + licenses | `source`, `licenses`, `notices` |
| Package integrity (statement hash, page range, count) | `statement` |

**No balloon color.** `problem.balloon` does not exist and must not be reintroduced.
**No `notices` block.** Rights/licensing go in `licenses` and `source`.

## Languages and time limits

Canonical order (also the order in `exampleCodes` and `limits`):

```text
python, kotlin, java, cpp, c, csharp, rust, go, groovy, javascript
```

- Kotlin is **Kotlin script** (`.kts`): top-level statements, **no `fun main`**.
- C# uses **Mono** convention: `class Program` with `static void Main()`.
- Java uses `public class Main`.
- `timeMs` is the per-language maximum (the `timeMax` requirement). Integer from
  `1000` to `60000`, in `100` ms increments, exactly once per language.
- Defaults use a generous 15000 ms base and X-IDE's multipliers, producing well-spaced
  steps for slow or thermally throttled machines: C/C++/Go/Rust 15000; Java/JavaScript/
  Python/C# 30000; Groovy 45000; Kotlin 60000. These are fictional preparation limits,
  not official OBI limits.
- Compilation is governed separately by X-IDE (30000 ms default).

## Subtasks

`project.subtasks` must be specific to the exercise: at least two subtasks, each with at
least one concrete case, `points` integers that sum to exactly `100`, and
`fictional: true` because they are project-authored scaffolding, not official OBI tests.
Cases use the `/submit` TestCase shape: `{ "input": "...", "expectedOutput": "..." }`.
The old generic placeholder subtasks (empty cases) are forbidden.

## Serialization

- UTF-8, no BOM, compact separators `,`/`:` when written to the ZIP comment.
- Key order is fixed by `build_metadata()` and the top-level list:
  `format`, `formatVersion`, `generator`, `xide`, `problem`, `statement`, `source`,
  `licenses`, `project`.
- `formatVersion` is `1.0.0`; unknown keys are rejected by the validator.
- ZIP comments are capped at 65535 bytes; the example is ~5.8 KB, leaving ample room.

## Rights

`licenses.statement` must state clearly: copyrighted rights remain with OBI/responsible institutions; no authorship or ownership is claimed; no explicit redistribution license was found; no copying authorization was granted by OBI. OBI supports teaching-related projects. Project-authored `exampleCodes`, subtasks and AI instructions are MIT. `problem.examples` is empty until each example's source and rights are reviewed; examples copied from an OBI PDF are not MIT.

## Full example

```json
{
  "format": "xide-exercise-archive",
  "formatVersion": "1.0.0",
  "generator": { "name": "X-IDE Exercise Mirror", "version": "1.0.0" },
  "xide": { "repository": "https://github.com/BrunoRNS/X-IDE", "reference": "develop" },
  "problem": {
    "title": "Festa Junina",
    "bigo": "n1",
    "recommentation": "O(1): the shortest route is twice the distance between the two extreme positions. Compare the three coordinates instead of simulating the trips.",
    "exampleCodes": [
      { "lang": "python", "code": "e, s, l = (int(input()) for _ in range(3))\nprint(2 * (max(e, s, l) - min(e, s, l)))\n" },
      { "lang": "kotlin", "code": "val (e, s, l) = List(3) { readLine()!!.trim().toInt() }\nprintln(2 * (maxOf(e, s, l) - minOf(e, s, l)))\n" },
      { "lang": "java", "code": "import java.util.Scanner;\n\npublic class Main {\n    public static void main(String[] args) {\n        Scanner in = new Scanner(System.in);\n        int e = in.nextInt(), s = in.nextInt(), l = in.nextInt();\n        System.out.println(2 * (Math.max(e, Math.max(s, l)) - Math.min(e, Math.min(s, l))));\n    }\n}\n" },
      { "lang": "cpp", "code": "#include <algorithm>\n#include <iostream>\n\nint main() {\n    int e, s, l;\n    std::cin >> e >> s >> l;\n    std::cout << 2 * (std::max({e, s, l}) - std::min({e, s, l})) << '\\n';\n    return 0;\n}\n" },
      { "lang": "c", "code": "#include <stdio.h>\n\nint main(void) {\n    int e, s, l;\n    if (scanf(\"%d %d %d\", &e, &s, &l) != 3) return 0;\n    int lo = e < s ? e : s;\n    if (l < lo) lo = l;\n    int hi = e > s ? e : s;\n    if (l > hi) hi = l;\n    printf(\"%d\\n\", 2 * (hi - lo));\n    return 0;\n}\n" },
      { "lang": "csharp", "code": "using System;\n\nclass Program {\n    static void Main() {\n        int e = int.Parse(Console.ReadLine());\n        int s = int.Parse(Console.ReadLine());\n        int l = int.Parse(Console.ReadLine());\n        Console.WriteLine(2 * (Math.Max(e, Math.Max(s, l)) - Math.Min(e, Math.Min(s, l))));\n    }\n}\n" },
      { "lang": "rust", "code": "use std::io::{self, Read};\n\nfn main() {\n    let mut input = String::new();\n    io::stdin().read_to_string(&mut input).unwrap();\n    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();\n    let lo = *v.iter().min().unwrap();\n    let hi = *v.iter().max().unwrap();\n    println!(\"{}\", 2 * (hi - lo));\n}\n" },
      { "lang": "go", "code": "package main\n\nimport \"fmt\"\n\nfunc main() {\n    var e, s, l int\n    fmt.Scan(&e, &s, &l)\n    lo, hi := e, e\n    for _, v := range []int{s, l} {\n        if v < lo { lo = v }\n        if v > hi { hi = v }\n    }\n    fmt.Println(2 * (hi - lo))\n}\n" },
      { "lang": "groovy", "code": "def (e, s, l) = System.in.withReader { it.readLines().take(3)*.trim()*.toInteger() }\nprintln 2 * ([e, s, l].max() - [e, s, l].min())\n" },
      { "lang": "javascript", "code": "const fs = require(\"fs\");\nconst [e, s, l] = fs.readFileSync(0, \"utf8\").trim().split(/\\s+/).map(Number);\nconsole.log(2 * (Math.max(e, s, l) - Math.min(e, s, l)));\n" }
    ],
    "examples": [],
    "limits": [
      { "lang": "python", "timeMs": 30000 },
      { "lang": "kotlin", "timeMs": 60000 },
      { "lang": "java", "timeMs": 30000 },
      { "lang": "cpp", "timeMs": 15000 },
      { "lang": "c", "timeMs": 15000 },
      { "lang": "csharp", "timeMs": 30000 },
      { "lang": "rust", "timeMs": 15000 },
      { "lang": "go", "timeMs": 15000 },
      { "lang": "groovy", "timeMs": 45000 },
      { "lang": "javascript", "timeMs": 30000 }
    ],
    "pdf": "statement.pdf"
  },
  "statement": {
    "sha256": "0000000000000000000000000000000000000000000000000000000000000000",
    "pageCount": 2,
    "sourcePages": { "start": 3, "end": 4 }
  },
  "source": {
    "creator": "Brazilian Olympiad in Informatics (OBI)",
    "pdfUrl": "https://olimpiada.ic.unicamp.br/static/extras/obi2025/provas/ProvaOBI2025_f1p2.pdf",
    "pageUrl": "https://olimpiada.ic.unicamp.br/passadas/OBI2025/"
  },
  "licenses": {
    "statement": "Proprietary. The statement PDF remains subject to OBI and the responsible institutions' rights and terms; this repository grants no redistribution license.",
    "examples": "Project-authored solution examples (exampleCodes) and subtasks are MIT. Examples copied or adapted from an OBI PDF are NOT MIT and remain subject to OBI's terms; leave the input/output examples empty until reviewed.",
    "subtasks": "MIT",
    "aiInstructions": "MIT"
  },
  "project": {
    "aiInstructions": "You are a supportive programming tutor. Help the learner understand the statement and develop their own solution through concise questions, hints, and explanations. Do not claim fictional subtasks are official tests. This is for practice only: do not assist during any contest or assessment whose rules prohibit AI use. MIT License.",
    "subtasks": [
      { "name": "School at one end of the street", "points": 20, "fictional": true, "cases": [{ "input": "1\n9\n5\n", "expectedOutput": "16\n" }] },
      { "name": "School between the market and the shop", "points": 30, "fictional": true, "cases": [{ "input": "5\n1\n9\n", "expectedOutput": "16\n" }] },
      { "name": "Extreme coordinates on the street", "points": 50, "fictional": true, "cases": [{ "input": "0\n1000\n999\n", "expectedOutput": "2000\n" }] }
    ]
  },
  "notices": {
    "limits": "timeMs is the maximum execution time (timeMax) per language, in integer milliseconds, for all 10 X-IDE languages. The minimum is 1000 ms. Defaults use a generous 15000 ms base with X-IDE's multipliers (C/C++/Go/Rust 1x, Java/JavaScript/Python/C# 2x, Groovy 3x, Kotlin 4x), giving well-spaced 15000/30000/45000/60000 ms steps so slow or thermally throttled machines are not judged unfairly. They are not official OBI limits. X-IDE caps execution at 60000 ms per subtask and governs compilation separately (30000 ms by default). No balloon color is included.",
    "subtasks": "Exercise-specific subtasks authored by this project; they are not judging data, scores, or OBI content. MIT License. Cases use the /submit TestCase shape (input, expectedOutput).",
    "rights": "Independent study catalogue. Not affiliated with or endorsed by OBI or X-IDE. No redistribution license for OBI content is claimed."
  }
}
```
