docker run --rm \
  --network none \
  --read-only \
  --cap-drop ALL \
  --security-opt no-new-privileges \
  --user "$(id -u):$(id -g)" \
  -v "$PWD":/work:ro \
  -w /work \
  python:3.12-slim python toy_agent.py