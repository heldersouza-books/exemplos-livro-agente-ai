docker run --rm `
  --network none `
  --read-only `
  --cap-drop ALL `
  -e PYTHONDONTWRITEBYTECODE=1 `
  -v "${PWD}:/work:ro" `
  -w /work `
  python:3.12-slim python -m unittest -v