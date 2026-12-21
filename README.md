# Using local AI to help check software

I built a local lab to study whether AI can help developers find and fix software problems before an update reaches users. The AI runs on equipment I control, rather than requiring code to be sent to an outside AI service.

**Status: deployed to the local lab environment.** I have confirmed that deployment. This is not an independent check of every safeguard, and I have not published results showing that AI improves detection or saves time. Large-team use and emergency releases are planned uses, not completed production events.

Read the [full account](CASE_STUDY.md) or the [illustrated web page](index.html).

## What the project does

CI/CD means continuous integration and continuous delivery. It is an organized, partly automated process for checking software changes and preparing updates. This project adds an AI review to that process, while keeping people in charge of approvals and releases.

Ordinary tests and security tools run first. The AI receives selected warnings and relevant code, explains what might be wrong and may suggest a repair. A developer checks the answer. The AI cannot approve its own work or silently remove a warning.

## Why I chose this approach

I already had suitable AI hardware. Keeping the work local gives me more control over code and review records and avoids requiring an outside AI service for each review. It still takes electricity, maintenance and careful access controls.

I chose not to ask a model to review every line of every change. Existing testing tools are better suited to many routine checks. The research is whether an extra AI review helps where context matters.

## The lab

![Diagram of the workstation and companion device](assets/diagrams/lab.svg)

The main workstation has an AMD Threadripper PRO 3955WX with **16 cores / 32 threads**, 256 GB of memory, a 4 TB solid-state drive and four RTX 3090 graphics cards with 24 GB each. A Raspberry Pi 5 with 8 GB serves as a companion coordination device. The full account lists the remaining hardware.

The graphics cards have 96 GB of memory in total, but that is not one shared block every program can use. The 250 W/card power target is a setting, not a guarantee of whole-system electrical safety.

![Diagram showing separate roles within the lab](assets/diagrams/proxmox.svg)

Proxmox lets the workstation run several virtual machines: separate computing environments on the same hardware. I used those to separate project services, temporary testing jobs, AI processing and a staging area where updates can be tried safely. A broker controls the connection between testing jobs and the AI.

All the virtual machines still rely on the same physical workstation. Separation does not remove that shared point of failure or replace network rules and permissions. The diagram's resource figures are planning budgets, not verified current assignments.

## How a team would use it

![Diagram of the software review process](assets/diagrams/pipeline.svg)

A developer submits a change for review. Ordinary checks run, then AI examines selected findings. The developer investigates, and an authorized reviewer decides what to accept. The tested version is packaged and checked in a separate staging area.

Semgrep CE, Gitleaks and Trivy are the baseline security tools selected for this workflow. I use Qwen/Qwen3.8-27B as the local AI model. That model choice is confirmed by me, not independently audited. Other models discussed in the full account are candidates for future comparison. I have not published measurements of accuracy or speed.

For teams building AI-powered applications, a separate planned test track would examine misleading instructions, data exposure and tool permissions. Testing an AI model alone would not prove the application safe.

## Emergency repairs and later updates

![Diagram of an urgent repair and its path into a later update](assets/diagrams/hotfix.svg)

An urgent repair would start from the version users actually have. It would include a focused fix, independent review and a regression test, which checks that the original problem does not return. Approval and a defined set of checks would still be required. Any delayed testing would have an owner and deadline.

The team would check the emergency update, watch its behavior and prepare a way to go back if necessary, including any effects on stored data. Both the fix and its test would then move into the main development version and other affected supported versions. The later official update would receive the full test process and its own newly built package.

## Future research

I plan to study whether this design could support a large team using GitHub or GitLab. Those services help teams store code, review changes and run checks. The research would measure busy-period delays, costs, recovery from failures and protection of each team's information. A cloud pilot would require approval before any private code or lab data was moved.

The term auto-remediation means automatically proposing or making a repair. I would start with suggestions and draft review requests, not unrestricted access to release software. Any later trial accepting low-risk changes automatically would need proven checks, explicit rules and a tested way to stop or undo changes.

I also want to develop a team-approved style guide: written conventions for names, formatting, tests, logging and safe handling of information. AI could help explain the guide or propose improvements, but maintainers would own the rules. Ordinary formatting and code-checking tools would enforce rules they can check reliably.

## What I need to measure

The question is whether AI finds real problems that other checks missed, how often it raises false alarms, and whether its repairs work without breaking anything else. Developer time, waiting time and operating cost matter too.

The full account explains those planned comparisons and the evidence needed before expanding to more projects or more automation. The lab is a place to conduct that research, not proof of a benefit.

The four illustrations are diagrams, not photographs. Private system details are excluded. Technical references appear in the [full account](CASE_STUDY.md).
