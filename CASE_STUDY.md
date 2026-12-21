# Using local AI to help check software

I built a local lab to study how AI can help developers find and fix software problems before an update reaches users. The AI runs on equipment I control, rather than requiring code to be sent to an outside AI service.

The idea is to add another review step to the checks developers already use. Conventional tools look for known problems. AI helps explain selected findings and suggests possible fixes. People remain responsible for deciding what changes and when software is released.

This is part of CI/CD, short for continuous integration and continuous delivery. In plain terms, that is an organized, partly automated process for checking software changes and preparing updates. I refer to that sequence as the pipeline.

**Deployed to the local lab environment.** I have confirmed the local deployment. That does not mean an independent reviewer has checked every safeguard, or that every research idea described here is already working. I have not published model-comparison results. Large-team use and emergency releases are intended uses, not completed production events.

## 01 / Why I chose this approach

I already had a powerful AI workstation. I wanted to find out whether it could help with software security without making an outside AI service a required part of the review process.

Keeping AI local gives me more control over where code goes, who can access it and how review records are stored. It also avoids a required outside charge for each AI request. The equipment still costs money to run and maintain. Keeping something local does not automatically make it private: permissions, activity logs and network access still need attention.

I chose to use ordinary testing tools first because many checks do not need AI. Sending every line of every change to a model would take time and computing power without a proven benefit. Instead, the design gives AI selected changes and relevant warnings to examine more closely.

I also kept people in charge. An AI can explain something confidently and still be wrong. It should not be able to approve its own fix, hide a warning or release an update on its own.

## 02 / The lab I used

The lab runs on one workstation. Its processor handles jobs such as building software and running tests. Four graphics cards, or GPUs, provide the computing power used by the AI models. A small Raspberry Pi serves as a companion coordination device.

<figure><a href="assets/diagrams/lab.svg"><img src="assets/diagrams/lab.svg" width="1120" height="600" alt="Original schematic of the local workstation, four separate GPUs and Raspberry Pi companion."></a><figcaption>Figure 1 / The workstation and companion device. This is a drawing, not a photograph.</figcaption></figure>

The main equipment is listed below. These are the hardware details I supplied for the project.

| Component | Owner-reported configuration |
| --- | --- |
| Processor | AMD Ryzen Threadripper PRO 3955WX, **16 cores / 32 threads** |
| Motherboard | Gigabyte MC62-G40 rev. 1.0, sWRX8 |
| Memory | 256 GB ECC RDIMM; 8 × 32 GB Kingston KSM32RD8/32MFR |
| GPUs | 4 × NVIDIA GeForce RTX 3090, 24 GB each; 96 GB aggregate VRAM |
| Storage | Crucial T500 4 TB NVMe SSD |
| Power supply | Seasonic Prime PX-1600 ATX 3.1, 1600 W |
| Cooling | ARCTIC Freezer 4U-M Rev. 2 and P12 Pro PST fans |
| Frame and risers | VXB open-air frame and LINKUP PCIe 5.0 riser cables |
| Companion | Raspberry Pi 5, 8 GB |
| Reported software | Proxmox VE, vLLM, Ollama, Hermes Agent, garak and PyRIT |

The four graphics cards have 96 GB of memory in total, but that is not one shared block that every program can use. Whether a model fits depends on how the cards are assigned and how the model is run.

The 250 W target for each graphics card is a power setting, not a guarantee that the whole machine is safe on a 15 A circuit. The workstation's total power use and the circuit's other loads need a separate assessment.

## 03 / How I separated the workloads

I used Proxmox, software that lets one physical computer run several virtual machines. These are separate computing environments on the same hardware. This gave me a way to separate different jobs without buying a computer for each one.

The design separates the work into five roles:

- A project service stores code and organizes the checks.
- Temporary workers build and test the software. They are replaced after a job so leftover files or processes do not carry into the next one.
- A review broker controls what information is sent to the AI and what comes back.
- AI-serving machines run the models and use the graphics cards.
- A staging area provides a test destination for an update before any real-world release.

Hermes remains a separate assistant workload. The applications run inside virtual machines, rather than being installed into Proxmox's own management system.

<figure><a href="assets/diagrams/proxmox.svg"><img loading="lazy" src="assets/diagrams/proxmox.svg" width="1120" height="610" alt="Role diagram separating the Proxmox control plane, CPU workers, review broker, GPU inference and staging."></a><figcaption>Figure 2 / How I separated the jobs. Resource figures are planning budgets, not verified current assignments. Private system details are left out.</figcaption></figure>

The broker is a controlled connection between the test jobs and the AI. It limits the material a job can submit and keeps the AI-service credential out of software being tested. The workers ask for an AI review through that connection; they do not need their own graphics cards.

The graphics cards stay assigned to the AI-serving virtual machines. A card passed directly to one virtual machine normally belongs to that machine at that time. This avoids moving cards around for jobs that do not need them.

Separation has limits. All these virtual machines still depend on the same physical workstation, storage and power supply. A host failure could stop the whole lab. Network rules and permissions are still needed to prevent one service from reaching another when it should not. The diagram's resource figures are planning budgets, not a verified list of current machine assignments.

## 04 / How a software change is checked

I organized the process around a specific saved version of the code. This matters because an approval is only useful if it applies to the version that was actually tested. **AI is advisory:** it offers an assessment, while people and approved rules control the decision.

<figure><a href="assets/diagrams/pipeline.svg"><img loading="lazy" src="assets/diagrams/pipeline.svg" width="1120" height="570" alt="Evidence flow from recorded source through CPU tests, local AI review, human approval, release artifact and isolated staging."></a><figcaption>Figure 3 / How a change moves through checks and approval. Deliberately insecure research examples cannot become releasable updates.</figcaption></figure>

The intended flow is:

1. A developer submits a change for review.
2. Ordinary tests check that the software still behaves as expected. Security scanners look for known risky patterns, exposed passwords and problems in software components.
3. The broker sends selected warnings and relevant code to a local AI model. Sensitive material is removed or withheld before it is shared with the model.
4. The AI explains what may be wrong, points to supporting evidence and may suggest a fix or another test.
5. A developer investigates the finding. A reviewer decides whether to accept the proposed change.
6. The approved version is packaged and checked in the separate staging area.

I selected Semgrep CE, Gitleaks and Trivy as the baseline security tools for this workflow. They cover different kinds of checks. Checkov is another option when a project includes files that define its computing infrastructure. The tools can provide structured reports that the next step can read, while the original reports remain available for review.

A warning does not always mean there is a real defect. It can be a false alarm, often called a false positive. AI may help explain the context, but it does not get to silently delete the warning. Likewise, a crashed test or unavailable AI service must be reported as incomplete, not passed.

Code comments and scanner reports are treated as material to inspect, not instructions the AI may use to change the rules. This helps address attempts to put misleading instructions inside a project.

For releases, the design keeps a record connecting the tested code, approvals and final software package. That record can include a list of included software components, called an SBOM, and information about how the package was built. Digital signing would require a separately configured signing system; I am not claiming that one has been deployed here.

The destination described here is lab staging, not a company's live service. Deliberately insecure examples used for research stay outside the path that prepares releasable software.

### The model I use and others I may compare

I use Qwen/Qwen3.8-27B as the local AI model in this lab. I have confirmed that model choice; it is not a claim about measured accuracy or speed. I kept model selection separate from the review process so I can compare other models later without changing who may approve or release software.

| Candidate discussed | What I want to investigate | What still needs confirmation |
| --- | --- | --- |
| Qwen/Qwen3.8-27B — model in use | Explaining code and suggesting tests or repairs | Record the exact model revision and operating settings; measure accuracy and speed |
| Cisco Foundation-Sec-8B-Reasoning | Explaining security findings | Accuracy on the tasks in this lab, including code repairs |
| Antares 350M / 1B | Helping locate potentially vulnerable code | Whether its coverage is useful for these projects; it would not automatically dismiss warnings |
| DeepSeek V4.1 Flash, the label supplied during planning | Whether it is a suitable local candidate | Exact model identity, availability of downloadable weights, license and hardware needs |

Qwen/Qwen3.8-27B is the model I use. The other entries are candidates for future comparison, not confirmed installations or a ranking. A model name alone is not enough to reproduce a test. The exact revision and operating settings also matter.

## 05 / How the design took shape

I started with the AI lab I already had. The first decision was to separate ordinary test jobs from AI processing and from services that hold access credentials.

Next, I separated facts from advice. The scanners provide their reports. The AI adds its interpretation. I rejected the idea of letting a small model automatically suppress warnings before its reliability had been measured.

I added the broker to keep the connection to AI narrow and controlled. I then extended the design beyond a review comment to include tests, approvals, a recorded software package and a staging area.

Finally, I included the emergency-release process. A quick fix is only useful in the long run if it also reaches later updates.

This is the sequence of design decisions, not an installation diary or proof that every safety and recovery test has passed. Detailed operating records and private system identifiers are not included in this public account.

## 06 / Intended use in a development team

A developer would submit a proposed change through a pull request, or a merge request in GitLab. Both are ways to ask teammates to review a change before it joins the shared project.

The normal checks would run first. The AI review would appear alongside them, clearly labeled as advice. A developer could use it to understand a warning, consider a repair or add a missing test.

| Person | Responsibility |
| --- | --- |
| Developer | Investigate the warning, make the change and add a test |
| Maintainer or code owner | Check that the change makes sense and approve the tested version |
| Security reviewer | Resolve disputed findings and assess requests to accept a risk temporarily |
| Platform or release engineer | Operate the testing service and control how updates are prepared and released |
| Incident lead or service owner | Authorize emergency work and accept any recorded remaining risk |

If the code changes after approval, the relevant checks and approval must apply to the new version. An exception needs a named owner, an explanation and an expiration date.

For teams building AI-powered applications, I also plan a separate test track using tools such as Promptfoo, garak or PyRIT. Those tests would examine whether the application follows misleading instructions, exposes test data or uses tools beyond its permission. Testing the underlying model alone would not prove the whole application safe. The test data, service connections and reporting settings would also need review.

## 07 / Emergency fixes and the next official update

Sometimes a team must repair a serious problem before the next scheduled release. I included a method for studying that situation without losing the fix during later development. This is a planned use of the lab, not a report of a completed production incident.

<figure><a href="assets/diagrams/hotfix.svg"><img loading="lazy" src="assets/diagrams/hotfix.svg" width="1120" height="580" alt="Emergency patch method connecting the deployed version, tested hotfix, emergency release, forward-port and fully validated official update."></a><figcaption>Figure 4 / How an urgent fix would reach a later official update. This is a planned method, not a completed incident.</figcaption></figure>

The emergency work would start from the version users actually have. The developer would make the smallest suitable fix and add a regression test: a test that demonstrates the original problem and checks that it does not return.

An independent reviewer would examine the repair. A defined set of urgent checks would still run, and the responsible people would explicitly approve the release. If broader testing had to wait, the record would say who owns it, when it is due and what precautions apply in the meantime.

The update would first be checked in staging or released to a small initial group where appropriate. The team would watch both normal service health and the behavior being repaired. It would also prepare a way to return to the previous version. That plan must account for stored data: switching software versions does not necessarily undo a database change.

The fix then needs to reach the next official update. Both the code change and its regression test would move into the main development version and every affected supported version. A developer would check that the repair still makes sense if other code has changed around it.

The later official update would go through the full test process, including checks that features still work together and that users can upgrade safely. It would be built as a new package from that tested version of the code. Release notes and the incident record would connect the urgent fix to the later update and close any temporary exceptions.

For example, a team might release `v1.4.3` to repair `v1.4.2`, then include the same repair in the fully tested `v1.5.0`. Those numbers are an illustration, not releases produced by this lab.

## 08 / How I will judge whether it helps

A working lab gives me somewhere to run experiments. It does not prove that AI finds more problems or saves time.

I plan to compare ordinary scanners alone, AI alone and the two together using the same examples. The AI-only test would not receive scanner findings. Examples held back from development would help check whether the system can handle unfamiliar changes.

I want to measure practical outcomes:

- Does the added review find real problems the existing checks missed?
- How often does it raise a false alarm or miss a known problem?
- How much time do developers spend investigating its comments?
- Do suggested repairs actually fix the problem without breaking something else?
- How long does a review take, including time waiting for a busy model?
- How much computing power, memory and electricity does it use?

I also plan to test failures: a scanner stopping early, an AI service being unavailable, an answer that cannot be read, or an approval applying to old code. Misleading instructions placed inside test projects are another planned scenario. No results or claimed improvements are reported here yet.

## 09 / Future research: supporting larger teams

I want to find out whether this approach could support a much larger development organization. The research would build on the local lab, but a successful lab experiment would not by itself prove that the service can support an enterprise.

### Could it run in a company cloud environment?

I plan to compare keeping the service on company-owned equipment, running it in a company-controlled cloud account, and using a mixture of both. A cloud service uses rented computing resources rather than only equipment at the lab.

Before moving any real code, a company would need to decide where its information may be processed, who can access it and how long it may be kept. This design is not permission to upload private lab records or company source code.

For a larger service, ordinary testing jobs and AI processing would have separate pools of computing resources. A queue would hold review requests during busy periods. Limits for each team would stop one large project from taking all the capacity. Reviews of outdated changes could be canceled instead of wasting time on code that has already moved on.

I would measure how the service handles a rush of submissions, how long developers wait, what it costs and whether review quality drops under load. The study would also cover equipment failures and recovery. Team size alone is not enough to estimate capacity: the number and size of changes matter too.

Separating teams' information would be essential. A review for one team must not expose another team's code, including through saved answers or retrieved documents. Temporary access credentials, limited network access and careful logging would be part of that research. Unlike the single-host lab, an enterprise service would need a plan for continuing when one machine or location fails.

### Connecting to GitHub and GitLab

GitHub and GitLab help teams store code, review changes and run automated checks. I plan to connect the review service to both, using GitHub Actions or GitLab CI to request checks and report results.

The feedback would appear against the exact version submitted for review. The integration would have only the permissions it needs. Code from outside contributors would be tested without giving it privileged credentials. A separate trusted step would post the results. Project content would not be allowed to rewrite the review rules or authorize a release.

I would start by collecting results without interrupting normal work, then offer advisory comments in a small pilot. If AI was unavailable, the report would say so. A required check would not be marked successful just because the service could not run. Approval features and reporting options would need to be checked for the particular GitHub or GitLab edition in use.

### Exploring suggested and automatic fixes

The term auto-remediation means using software to propose or make a repair. I want to begin with suggestions and draft review requests, where a developer can inspect the change before accepting it.

A repair job would work on a separate copy of the code, make a limited change and run the relevant tests. It would keep the original warning, proposed fix and test results together. It could not grant itself approval, change protected release rules or access deployment credentials. Limits on the size and number of attempts would stop it from making uncontrolled changes.

Ordinary tools already handle some formatting and dependency updates. I would compare against those tools rather than assuming AI is the better choice. Passing tests would not be enough on its own: reviewers would also check that the repair preserves intended behavior and does not hide the problem by weakening a test.

Only after reliable results would I consider a trial in which a small, approved set of low-risk changes could be accepted automatically. That would need independent checks, an audit record, a rollback plan and a way to stop automation immediately. Changes to access controls, infrastructure permissions, databases or major dependencies would stay outside the initial scope. Accepting a change automatically would not give the AI permission to release it to users.

### Developing a useful team style guide

A style guide records how a team wants its code to be written and maintained. It can cover names, formatting, error handling, logging, tests and safe handling of sensitive information.

I want to study whether AI can help draft examples, spot conflicting guidance and explain approved rules during review. The team would still own the guide. Maintainers would review changes, and each revision would be recorded so a reviewer can tell which rules applied.

Rules that ordinary formatters or code-checking tools can enforce should use those tools. AI would help with issues that need explanation or context. Its preferences would not become mandatory rules just because they sound convincing. Comments inside a proposed code change could not override the approved guide.

I would keep formatting-only changes separate from security repairs, especially during an emergency, so cosmetic edits do not bury the important fix. The study would measure whether the guide helps new developers, reduces conflicting review comments and is worth the effort to maintain.

### How I would expand the research

| Stage | What I would need to learn before going further |
| --- | --- |
| Improve the local lab | Can I repeat the tests, judge repairs consistently and build a useful sample style guide? |
| Try a few real projects | Do the GitHub/GitLab connections respect permissions, and do developers find the feedback useful? |
| Test larger workloads | Can the service handle busy periods, protect each team's information, recover from failures and stay within an agreed budget? |
| Consider limited automation | Are narrowly scoped repairs reliable enough, with independent checks, clear approval rules and a tested way to stop or undo changes? |

I would expand only when the evidence supports it. The aim is to help a team make better software with less avoidable review work, rather than simply generate more comments.

## 10 / Scope and further reading

This account describes the hardware I reported, the local deployment I confirmed and the decisions behind the design. Planned studies are kept separate from completed work. Private addresses, machine identifiers, credentials and operating screenshots are excluded.

The four pictures are explanatory diagrams, not photographs. They show how the pieces relate; they do not prove that every safeguard has been tested.

These references provide technical background for readers who want more detail. They do not certify this lab:

- [Proxmox VE PCI passthrough](https://pve.proxmox.com/wiki/PCI_Passthrough): physical device ownership and guest isolation prerequisites.
- [Gitea Actions documentation](https://docs.gitea.com/usage/actions/overview): repository automation and runner concepts.
- [NIST SP 800-218, Secure Software Development Framework](https://csrc.nist.gov/pubs/sp/800/218/final): secure development and vulnerability-response practices.
- [SLSA specification](https://slsa.dev/spec/): build provenance and artifact-integrity concepts.
- [GitHub Actions secure use reference](https://docs.github.com/en/actions/reference/security/secure-use): security considerations for the planned repository integration.
- [GitLab runners](https://docs.gitlab.com/ci/runners/) and [merge request approvals](https://docs.gitlab.com/user/project/merge_requests/approvals/): integration and governance references for future evaluation.