docker build -t agent-lab:dev .
docker run --rm `
  --network none `
  --read-only `
  --cap-drop ALL `
    --security-opt no-new-privileges `
  --env-file .env `
  agent-lab:dev