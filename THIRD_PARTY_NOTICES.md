# Third-Party Notices

This file records the third-party software shipped with the platform and the
licenses under which those components are used. Python packages were inventoried
from the service runtime environment; frontend dependencies are listed at the end.

## Summary

| License | Components |
| --- | --- |
| Apache-2.0 | 22 |
| Apache-2.0 OR BSD-3-Clause | 3 |
| Apache-2.0 OR MIT | 3 |
| BSD-2-Clause | 4 |
| BSD-3-Clause | 35 |
| ISC | 1 |
| MIT | 91 |
| MIT-0 | 1 |
| MIT-CMU | 1 |
| MPL-2.0 | 1 |
| MPL-2.0 AND (Apache-2.0 OR MIT) | 2 |
| Mixed permissive bundle (multiple embedded components) | 2 |
| PSF-2.0 | 3 |

## Copyleft review

- **No GPL/AGPL/LGPL-licensed dependency is used directly.**
- **MPL-2.0 (weak, file-level copyleft):** `certifi`, `orjson` and `tqdm`. They
  are used unmodified; their own files remain under the MPL, the license text is
  reproduced by this notice, and their sources are available from the upstream
  projects. No modifications are distributed, so no additional source offer is
  required beyond this notice.
- **`scipy`** is BSD-3-Clause but its binary wheel embeds the GCC runtime
  (`libgfortran`, GPL-3.0-or-later **WITH** the GCC Runtime Library Exception
  3.1) and OpenBLAS/LAPACK (BSD variants). The GCC exception explicitly permits
  combining and conveying independent modules (this application) with the
  runtime under terms of your choice, so the proprietary license below is not
  affected. No GPL-covered code is modified or redistributed in source form.
- **`polars`** reports MIT-style terms for its own code plus BSD/MIT portions
  from NVIDIA; its metadata contains no copyleft grant.
- **`en_core_web_sm`** package metadata reports MIT. Model artifacts downloaded
  at runtime are not redistributed by this repository.

## Python components

| Package | Version | License |
| --- | --- | --- |
| accelerate | 1.16.0 | Apache-2.0 |
| annotated-doc | 0.0.7 | MIT |
| annotated-types | 0.8.0 | MIT |
| anyio | 4.16.0 | MIT |
| attrs | 26.1.0 | MIT |
| beautifulsoup4 | 4.15.0 | MIT |
| blis | 1.3.4 | BSD-3-Clause |
| catalogue | 2.0.10 | MIT |
| certifi | 2026.11.20 | MPL-2.0 |
| cffi | 2.1.1 | MIT-0 |
| charset-normalizer | 3.5.3 | MIT |
| click | 8.5.1 | BSD-3-Clause |
| cloudpathlib | 0.26.0 | MIT |
| colorama | 0.4.6 | BSD-3-Clause |
| colorlog | 6.12.0 | MIT |
| confection | 1.3.4 | MIT |
| cryptography | 50.0.2 | Apache-2.0 OR BSD-3-Clause |
| cymem | 2.0.16 | MIT |
| defusedxml | 0.7.1 | PSF-2.0 |
| dill | 0.4.1 | BSD-3-Clause |
| distro | 1.9.0 | Apache-2.0 |
| doclang | 0.10.1 | Apache-2.0 |
| docling | 2.156.0 | MIT |
| docling-core | 2.109.0 | MIT |
| docling-ibm-models | 4.0.5 | MIT |
| docling-parse | 7.28.0 | MIT |
| docling-slim | 2.156.0 | MIT |
| en_core_web_lg | 3.8.0 | MIT |
| en_core_web_sm | 3.8.0 | MIT |
| et_xmlfile | 2.0.0 | MIT |
| Faker | 40.69.0 | MIT |
| fastapi | 0.165.1 | MIT |
| filelock | 4.3.2 | MIT |
| filetype | 1.2.0 | MIT |
| flatbuffers | 25.12.19 | Apache-2.0 |
| fsspec | 2026.9.0 | BSD-3-Clause |
| h11 | 0.16.0 | MIT |
| hf-xet | 1.8.0 | Apache-2.0 |
| httpcore | 1.0.9 | BSD-3-Clause |
| httpcore2 | 2.18.0 | BSD-3-Clause |
| httptools | 0.9.0 | MIT |
| httpx | 0.29.0 | BSD-3-Clause |
| httpx2 | 2.18.0 | BSD-3-Clause |
| huggingface_hub | 2.6.0 | Apache-2.0 |
| idna | 3.21 | BSD-3-Clause |
| iniconfig | 2.3.1 | MIT |
| Jinja2 | 3.1.6 | BSD-3-Clause |
| jsonpatch | 1.48 | BSD-3-Clause |
| jsonpointer | 3.12 | BSD-3-Clause |
| jsonref | 1.1.0 | MIT |
| jsonschema | 4.26.0 | MIT |
| jsonschema-specifications | 2025.9.1 | MIT |
| kernels | 0.19.1 | Apache-2.0 |
| langchain-core | 1.9.0 | MIT |
| langchain-protocol | 0.0.22 | MIT |
| langcodes | 3.5.1 | MIT |
| langgraph | 1.2.25 | MIT |
| langgraph-checkpoint | 4.3.2 | MIT |
| langgraph-prebuilt | 1.1.3 | MIT |
| langgraph-sdk | 0.4.14 | MIT |
| langsmith | 0.16.8 | MIT |
| latex2mathml | 3.81.1 | MIT |
| lxml | 6.2.1 | BSD-3-Clause |
| mail-parser | 4.13.0 | Apache-2.0 |
| markdown-it-py | 4.3.0 | MIT |
| marko | 2.2.5 | MIT |
| MarkupSafe | 3.0.4 | BSD-3-Clause |
| mdurl | 0.1.2 | MIT |
| mpire | 2.10.2 | MIT |
| mpmath | 1.3.0 | BSD-3-Clause |
| multiprocess | 0.70.19 | BSD-3-Clause |
| murmurhash | 1.0.16 | MIT |
| networkx | 3.7 | BSD-3-Clause |
| numpy | 2.4.6 | MIT |
| olefile | 0.47 | BSD-3-Clause |
| omegaconf | 2.4.0 | BSD-3-Clause |
| onnxruntime | 1.32.0 | MIT |
| opencv-python-headless | 5.1.0.95 | Apache-2.0 |
| openpyxl | 3.1.5 | MIT |
| opentelemetry-api | 1.45.3 | Apache-2.0 |
| orjson | 3.13.0 | MPL-2.0 AND (Apache-2.0 OR MIT) |
| ormsgpack | 1.13.1 | Apache-2.0 OR MIT |
| packaging | 26.4 | Apache-2.0 OR BSD-3-Clause |
| pandas | 3.1.2 | BSD-3-Clause |
| phonenumbers | 9.0.45 | Apache-2.0 |
| pillow | 13.0.0 | MIT-CMU |
| pluggy | 1.7.0 | MIT |
| polars | 2.2.0 | Mixed permissive bundle (multiple embedded components) |
| polars-runtime-32 | 2.2.0 | MIT |
| polyfactory | 3.5.0 | MIT |
| preshed | 3.0.13 | MIT |
| presidio_analyzer | 2.2.366 | MIT |
| presidio_anonymizer | 2.2.366 | MIT |
| protobuf | 7.36.2 | BSD-3-Clause |
| psutil | 7.2.2 | BSD-3-Clause |
| pyclipper | 1.4.0 | MIT |
| pycparser | 3.12 | BSD-3-Clause |
| pydantic | 2.14.4 | MIT |
| pydantic-settings | 2.16.4 | MIT |
| pydantic_core | 2.50.5 | MIT |
| Pygments | 2.21.0 | BSD-2-Clause |
| pylatexenc | 2.11 | MIT |
| pypdfium2 | 5.15.2 | Apache-2.0 OR BSD-3-Clause |
| pytest | 9.2.0 | MIT |
| python-dateutil | 4.0.0 | BSD-3-Clause |
| python-docx | 1.2.0 | MIT |
| python-dotenv | 1.2.4 | BSD-3-Clause |
| python-multipart | 0.0.34 | Apache-2.0 |
| python-oxmsg | 0.0.2 | MIT |
| python-pptx | 1.0.2 | MIT |
| pywin32 | 312 | PSF-2.0 |
| PyYAML | 6.0.4 | MIT |
| rapidocr | 3.10.0 | Apache-2.0 |
| referencing | 0.37.0 | MIT |
| regex | 2026.12.2 | Apache-2.0 |
| requests | 2.34.2 | Apache-2.0 |
| requests-file | 3.0.1 | Apache-2.0 |
| requests-toolbelt | 1.0.0 | Apache-2.0 |
| rich | 15.0.0 | MIT |
| rpds-py | 2026.9.1 | MIT |
| rtree | 1.4.1 | MIT |
| ruff | 0.17.6 | MIT |
| safetensors | 0.8.0 | Apache-2.0 |
| scipy | 1.18.1 | Mixed permissive bundle (multiple embedded components) |
| semchunk | 3.2.5 | MIT |
| setuptools | 84.2.1 | MIT |
| shapely | 2.2.0 | BSD-3-Clause |
| shellingham | 1.5.4 | ISC |
| six | 1.17.0 | MIT |
| smart_open | 10.0.2 | MIT |
| sniffio | 1.3.1 | Apache-2.0 OR MIT |
| soupsieve | 4.1.4 | MIT |
| spacy | 3.8.18 | MIT |
| spacy-legacy | 3.0.12 | MIT |
| spacy-loggers | 1.0.5 | MIT |
| srsly | 2.5.6 | MIT |
| starlette | 1.10.0 | BSD-3-Clause |
| sympy | 1.14.0 | BSD-3-Clause |
| tabulate | 0.10.0 | MIT |
| tenacity | 9.2.1 | Apache-2.0 |
| thinc | 8.3.14 | MIT |
| tldextract | 5.4.0 | BSD-3-Clause |
| tokenizers | 0.23.3 | Apache-2.0 |
| tomlkit | 0.15.3 | MIT |
| torch | 2.15.0 | Apache-2.0 OR MIT |
| torchvision | 0.29.2 | BSD-3-Clause |
| tqdm | 4.70.1 | MPL-2.0 AND (Apache-2.0 OR MIT) |
| transformers | 5.26.0 | Apache-2.0 |
| tree-sitter | 0.26.1 | MIT |
| tree-sitter-c | 0.24.2 | MIT |
| tree-sitter-javascript | 0.25.0 | MIT |
| tree-sitter-python | 0.25.0 | MIT |
| tree-sitter-typescript | 0.23.2 | MIT |
| truststore | 0.10.5 | MIT |
| typer | 0.27.3 | MIT |
| typing-inspection | 0.4.5 | MIT |
| typing_extensions | 4.16.0 | PSF-2.0 |
| tzdata | 2026.6 | Apache-2.0 |
| urllib3 | 2.8.0 | MIT |
| uuid_utils | 0.20.0 | BSD-3-Clause |
| uvicorn | 0.55.0 | BSD-3-Clause |
| wasabi | 1.1.3 | MIT |
| watchfiles | 1.3.0 | MIT |
| weasel | 1.0.1 | MIT |
| websockets | 17.4 | BSD-3-Clause |
| wrapt | 2.5.2 | BSD-2-Clause |
| xlsxwriter | 3.3.5 | BSD-2-Clause |
| xxhash | 4.1.0 | BSD-2-Clause |
| zstandard | 0.25.0 | BSD-3-Clause |

## Frontend components

| Package | License |
| --- | --- |
| Next.js (incl. React / ReactDOM) | MIT |
| SWC / Next build toolchain | Apache-2.0 (with BSD/Boost-licensed portions) |
| TypeScript compiler | Apache-2.0 |

## Compliance notes

- Permissive components (MIT, BSD, Apache-2.0, ISC, PSF) require copyright and
  license notices to accompany distribution; this file provides them.
- The proprietary license in `LICENSE` applies only to the original work
  authored for CareTech Digital. Bundled third-party components retain their
  own licenses and are not re-licensed.
- Runtime-downloaded model artifacts (Docling layout/table models, spaCy
  language models) are not redistributed here; confirm each upstream license
  before shipping a derived product.
