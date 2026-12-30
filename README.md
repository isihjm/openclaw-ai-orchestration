# Building an OpenClaw Assistant on Older Hardware

**English** · [日本語](README.ja.md)

**Do I need a new computer to put AI to work?** So far, I've kept the Windows PC I use for browsing and watching videos. I'm building my assistant on a Core i5-8400, 16 GB of RAM and a GTX 1080 Ti with 11 GB of VRAM.

I'm not an engineer by trade. I want people to use AI for school, work and creative projects regardless of budget, location or technical experience. I also want to know whether I actually get time back once I count supervision and corrections.

**I've spent ¥0 on additional purchases for this project so far.** I use hardware I own, free allowances and services I already have access to. That figure excludes electricity, existing subscriptions and my time.

## What I've tried

| Problem | Result |
| --- | --- |
| Running a local model on an older GPU | I ran a 4-bit Gemma 4 12B with llama.cpp and monitored memory left for everyday applications. |
| Long supervision prompts | I trimmed two prompts from 32,336 characters to 4,488, then restored some detail. At 4,745 characters they were about 85% shorter than the originals. |
| Incomplete startup instructions | In 305 isolated cases, a prototype preserved required instructions in 186 and issued warnings in 119. No case silently lost a required instruction. |

This notebook includes [four offline experiments](#run-the-experiments). My live setup and private records stay off GitHub.

## One task from start to finish

I needed a patch from a cloud workspace on my desktop. I created the file in Lightning AI Studio, transferred it to Windows and compared the SHA-256 digests at both ends. They matched. That closed the transfer task. Applying the patch and checking whether it fixed the original problem would require separate evidence.

## The assistant said "Updated." The file hadn't changed.

The run ended normally. When I opened the original file, nothing had changed. Looking back through the run, I found two failed tool calls.

That made me wonder about the opposite case. **If I never get a reply, is it safe to ask again?** If a connection drops just after a message arrives, a second attempt could send it twice.

I now check the tool results from the same run and read back the destination when I can. If the outcome is unclear, I put that action on hold. Independent work can continue.

### Compare the reply with the file

The [Python experiment](examples/readback.py) creates temporary files containing synthetic records. It tries to change a draft to approved, simulates a skipped write or a lost reply, then opens the file again.

![Four test results. A Done reply can leave the file unchanged, and a missing reply can follow a successful write.](examples/readback.png)

**All four cases matched their expected results.** The last row is the interesting one. The experiment counts one write, but the checker never sees the counter. It can't read the file either. Reporting “unknown” here matters because a second write could repeat work that already happened.

## Run the experiments

These small examples use synthetic data and simulated failures. They run offline without API keys.

| Example | What to look for |
| --- | --- |
| [File readback](examples/readback.py) | Four cases using real temporary files. A reply and a saved value can disagree. |
| [Incomplete instructions](examples/instructions.py) | Four byte comparisons, including a missing last line and a same-length edit that reverses a rule. |
| [Lost reply](examples/lost_reply.py) | Four cases after reopening a database. Hold an uncertain action, but accept the same text under an independent request ID. |
| [Browser example](examples/check-update.html) | Six cases including a stale record and a wrong ID. Download the HTML file and open it locally. |

<details>
<summary>Python commands and limits of the results</summary>

Download and extract the repository. Use Python 3.9+ from the folder containing this README. No packages are required. With the Windows Python launcher, replace `python3` with `py -3`.

```sh
python3 examples/readback.py
python3 examples/instructions.py
python3 examples/lost_reply.py
```

Each script matched its four expected outcomes. The instruction example is separate from the 305 prototype cases above. The lost-reply example relies on a unique request ID at a simulated SQLite receiver. It doesn't establish live Slack delivery guarantees or automatic recovery in OpenClaw.

</details>

## Finishing a step can still leave the job undone

Suppose I ask an assistant to get my backups working. It finds the cause, proposes a fix and passes a test. I still need to know whether the backup runs on my everyday PC.

I decide up front what would count as success. When a report arrives and at regular check-ins, I compare the evidence with the original goal and identify what's left. A script sent five-minute Slack reminders. I observed eight deliveries in 35 minutes. I still had to check whether the recipient acted.

## How much maintenance does one PC need?

I'm the only person using this PC. When I handed maintenance tasks to AI, I found that the assistant sometimes proposed repeating checks I had already done. Keeping up with those checks was becoming a job in itself.

For routine, low-risk work I check the target and the run log. I reuse test results when the relevant code and conditions still match. When a setting changes, I check what changed. When something breaks, I investigate the affected work. I still back up files before overwriting them and check the result afterward.

## How I work with AI

I use Grok and ChatGPT for research and code review. Independent tasks can run in parallel. For important changes I ask another assistant to check the original evidence. I decide what to adopt after checking the results myself.

**Make the work easy to find again.** I use consistent file names and folders. A shared index points to the current settings and instructions. Keeping recovery copies separate helps the next assistant find the same source even without the previous conversation.

**Move the work when memory is tight.** I run some heavier tests on Lightning AI Studio's free tier to leave room for everyday applications. I also use GitHub Codespaces for experiments. I skip a download if the local file already matches.

### Tracking the original goal

I track 12 goals and 40 subgoals. Each task has an ID, a target version, a completion criterion and supporting records. This diagram includes human decisions. Model selection and recovery still need supervision.

![Project workflow from acceptance criteria through routing, verification and progress review](docs/workflow.svg)

## Two details I nearly missed

- **Loaded can mean partly loaded.** Startup instructions could count as loaded even with the last line missing. That line might contain the rule that matters most. Recovery after a warning remains open.
- **Two models can share one allowance.** In a simulated run, I blocked a second request to an exhausted account while keeping a different account with the same provider available. Identifying the account before a later run sends remains open.

## Making room on an everyday PC

I tune multi-token prediction, context size and cache settings while watching how much memory remains for browsing and video.

I resume long reads where I left off and extract only the fields I need, keeping the original logs intact.

<details>
<summary>What changed when I trimmed tools and instructions?</summary>

Three tools accounted for 4,678 of 11,358 characters in one snapshot of tool definitions loaded up front. I kept web and memory tools directly available and checked that the browser could report its status when loaded on demand.

| Changes measured at different stages | Before | After |
| --- | ---: | ---: |
| Enabled skills | 20 | 15 |
| Tool index entries | 24 | 15 |
| Custom instructions for the tool bridge | 418 characters | 279 characters |
| Text in an MCP attachment | 3,833 characters | 3,147 characters |
| Two supervision prompts | 32,336 characters | 4,488 characters |

The five most-used tools stayed available. A later edit brought the supervision prompts to 4,745 characters.

One call reported 1,764 new input tokens and 27,768 read from cache (about 94%). I haven't measured the overall change in token usage or cost.

</details>

## What I want to find out next

| Question | Next step |
| --- | --- |
| How much work does it save? | Compare the same job locally and in the cloud. Count time, cost and human interventions until the result is correct. |
| Can work resume safely? | Avoid sending a message twice after a lost confirmation and a restart. |
| Can assistants learn from each other? | Carry decisions and sources across tasks and turn past mistakes into tests. |
| How long can I keep this PC? | Adjust the workload to available memory and power use and see how long I can postpone an upgrade. |
| Can more people get started? | Simplify setup and keep basic tasks working locally through a cloud outage. |

I want sensitive work to stay on my PC whenever possible. As I work with text, images and documents, I'll share more lessons in a form others can try on their own machines.
