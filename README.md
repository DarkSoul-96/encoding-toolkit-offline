# encoding-toolkit-offline — decode that Base64/Hex string locally, never paste it into a website

**Encode, decode and identify Base64, Base64URL, Hex and URL-encoded text — 100% offline, no dependencies, EN/AR. Built for learners who meet encoded strings in CTFs, logs and APIs.**
**رمّز وفكّ وتعرّف على Base64 وBase64URL وهيكس وترميز الروابط — أوفلاين بالكامل ومن غير مكتبات، بالعربي والإنجليزي. معمول للمتعلمين اللي بيقابلوا نصوص مرمّزة في الـ CTF واللوجز والـ APIs.**

## Try it | جرّبها

```bash
python3 encoding_toolkit.py encode base64 "hello world"     # aGVsbG8gd29ybGQ=
python3 encoding_toolkit.py decode base64 aGVsbG8gd29ybGQ=  # hello world
python3 encoding_toolkit.py decode hex 68656c6c6f           # hello
python3 encoding_toolkit.py detect aGVsbG8gd29ybGQ=
# [medium] base64: base64 alphabet and decodes to readable text (encoding is not encryption — anyone can decode it)
#   -> hello world
python3 encoding_toolkit.py detect 68656c6c6f --lang ar     # الشرح بالعربي
echo "aGVsbG8=" | python3 encoding_toolkit.py decode base64 # stdin works too
```

## Details | التفاصيل

Four formats, both directions, plus a `detect` mode that guesses what a mystery string is and explains why — in English or Arabic. Padding is optional when decoding Base64, and Hex accepts `0x` prefixes, spaces and colons (`68:65:6c:6c:6f`). Arabic and other UTF-8 text round-trips correctly in every format.

أربع صيغ رايح جاي، ووضع `detect` بيخمّن النص الغامض ده إيه وبيشرح ليه — بالإنجليزي أو العربي. حشو الـ Base64 اختياري وقت الفك، والهيكس بيقبل `0x` ومسافات ونقطتين. النص العربي وأي UTF-8 بيعدّي سليم في كل الصيغ.

Why offline? Encoded strings often hide tokens, flags or internal data. Pasting them into a random decoder website hands that data to a stranger. This tool never opens a connection. And remember: **encoding is not encryption** — Base64 hides nothing, it only repackages bytes.

ليه أوفلاين؟ النصوص المرمّزة غالبًا وراها توكنز أو فلاجز أو بيانات داخلية، ولصقها في موقع فكّ عشوائي بيسلّم البيانات دي لحد غريب. الأداة دي ما بتفتحش أي اتصال. وافتكر: **الترميز مش تشفير** — الـ Base64 ما بيخبيش حاجة، هو بس بيغلّف البايتات بشكل تاني.

Python 3.10+ standard library only.

## Tests | الاختبارات

```bash
python3 -m pytest tests/ -q
```

## Transparency | الشفافية

Built with AI assistance and published under Mohamed's (Dark Soul) supervision and review — not hand-written by him, and never claimed otherwise.
اتعملت بمساعدة الذكاء الاصطناعي واتنشرت تحت إشراف محمد (Dark Soul) ومراجعته — مش مكتوبة بإيده ومش بندّعي غير كده.

MIT License. ⭐ If it helped you, a star helps other learners find it.
