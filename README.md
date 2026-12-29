# bootcamp2020
Basic Website for bootcamp2020

## FreeLLMAPI

[FreeLLMAPI](https://github.com/tashfeenahmed/freellmapi) puts the free tiers of many AI providers behind one local address. It runs on your computer. It is not part of the public website.

You need Docker and Node.js 20.18 or newer.

1. Start the router:

   ```bash
   ./freellmapi/start.sh
   ```

2. Open http://localhost:3001 and create your account.
3. On the **Keys** page, add a key from at least one free provider.
4. Open this folder in Claude Code, approve the `freellmapi` MCP server, and say "Set up FreeLLMAPI for me" to link it.

Other OpenAI-compatible apps can use `http://localhost:3001/v1` with the unified key from the **Keys** page.

To stop it:

```bash
docker compose -f freellmapi/docker-compose.yml down
```

**Keep in mind**

- Never put a key in `index.html` or any other file in this repo.
- Do not send client details or other private data. Some free providers train on prompts.
- The project says it is for personal testing, not production. Use a paid API for a live website feature.
