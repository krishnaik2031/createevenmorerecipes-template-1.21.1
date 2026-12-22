# Cloud sessions

Claude Code can work on this repo on a cloud VM as well as on your own machine. A cloud VM gets a fresh clone from GitHub: it sees what is committed and pushed, and nothing under `~/.claude/`.

## Start one

1. Connect GitHub once at https://claude.ai/code (claude.ai account, not an API key).
2. Push your work.
3. In a terminal (VS Code's works) run `claude --cloud "/chat <plan>"`, or use claude.ai/code. The VS Code extension panel runs locally; its history's **Cloud** tab resumes cloud sessions.

## Environment settings (on claude.ai/code)

Java 21 and Gradle are preinstalled. Network access must reach these hosts (Full access, or add them under Allowed domains; this list comes from `build.gradle` and has not been proven by a cloud build yet):

```
maven.neoforged.net
maven.parchmentmc.org
libraries.minecraft.net
piston-meta.mojang.com
piston-data.mojang.com
resources.download.minecraft.net
maven.createmod.net
mvn.devos.one
maven.blamejared.com
cursemaven.com
www.cursemaven.com
mediafilez.forgecdn.net
edge.forgecdn.net
maven.ryanhcode.dev
services.gradle.org
plugins.gradle.org
```

Keep the default package-manager access on (pip, Maven Central). `tools/cloud_setup.sh` runs at session start (a hook in `.claude/settings.json`) and installs Pillow and Create's sources jar.

## What differs from local

| | Local | Cloud |
|---|---|---|
| Branch | worktree per task | the session branch |
| `/finish` | merges into `main`, pushes | pushes the branch, opens a PR |
| In-game check (`runClient`) | yes | no display: report visuals as unseen |
| Claude's memory | yes | no: keep plans and facts in `guide/` |

Merge the PR on GitHub before starting the next chat of a plan. The local checkout then needs `git pull fork main` (`/chat` does it). In a cloud clone the GitHub remote is `origin`; locally it is `fork`.

## Move a session

`claude --teleport` (clean working tree) brings a cloud session into your terminal. It is a copy: later local work does not go back to the cloud session.
