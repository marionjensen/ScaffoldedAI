# Context Engineering: What Your AI Sees

This lesson is a reading companion. The reading is [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents), an article from Anthropic's Applied AI team. It explains why the information you give an AI matters as much as the words you use to ask, and how to choose that information well.

The article was written for people who build AI agents. Its ideas also apply to anyone who uses AI every day: long chats, uploaded files, custom instructions, and projects.

**Choose how deep to go.** All three ways count.

- **Read it all.** The article takes about 15 to 20 minutes. Use the topics below as a guide while you read.
- **Read part of it.** Pick the topics that matter most to you, and read just those sections.
- **Scan it.** Read the headings and the first sentence of each paragraph, then read the topics below. Five minutes is enough to talk it through with the tutor.

Each topic below tells you which part of the article it covers, gives you the big idea in a few sentences, and suggests something to look for as you read. Where a section is mostly for people who build agents, the topic says so, and you can skim it. These notes point you to the article. They don't replace it.

## 1. From prompts to context

*In the article: "Context engineering vs. prompt engineering"*

Prompt engineering is about wording: how to phrase instructions so the AI does what you want. Context engineering is broader. It covers everything the AI sees when it answers, including instructions, tools, files, examples, and the whole conversation so far.

The context also changes as you go. Every turn adds something new, so deciding what the AI should see is never a one-time job.

**Read for:** What does the article say goes into "context," besides the prompt itself?

**In everyday use:** When you chat with an AI, your latest message is a small part of what it sees. The earlier messages, the files you attached, and any saved instructions are all part of the context too.

::: For builders
The article frames context engineering as the natural next step after prompt engineering, because agents run over many turns and each turn creates new information that has to be sorted for the next one.
:::

## 2. Why more context isn't better

*In the article: "Why context engineering is important to building capable agents"*

*Not building agents? Read the first few paragraphs, then skim the part about how models are built.*

It's tempting to give an AI everything, just in case. The article explains why that backfires. As the context gets longer, the AI gets worse at finding and using what's in it. The article calls this **context rot**.

It compares the AI's attention to human working memory. There's only so much to go around, and every extra piece of information uses some of it. The decline is gradual, not a sudden drop.

**Read for:** Why does the article treat context as a limited budget rather than a bigger-is-better space?

**In everyday use:** If a long chat starts to forget your earlier instructions or mix up details, context rot may be part of the reason. More information isn't always more help.

::: For builders
The article ties this to how transformers work. Every token relates to every other token, so the number of relationships grows much faster than the length. Models also see fewer very long sequences in training.
:::

## 3. What good context looks like

*In the article: "The anatomy of effective context"*

*Not building agents? Read the parts on system prompts and examples, and skim the part on tools.*

The article's guiding idea is to find the smallest set of high-signal information that makes the result you want most likely. It looks at three parts of context.

- **Instructions** should sit at the right altitude. Too rigid, and they break on cases you didn't plan for. Too vague, and the AI has to guess what you meant.
- **Tools** should be few, clear, and distinct. If a person couldn't tell which tool to use, neither can the AI.
- **Examples** still work well. A few varied, typical examples teach more than a long list of rules for every edge case.

**Read for:** What are the two ways instructions can miss the "right altitude," and what goes wrong with each?

**In everyday use:** Custom instructions and project instructions are system prompts. A short, clear set of instructions with one or two good examples often beats a page of rules.

::: For builders
The article suggests starting with a minimal prompt on the best model you have, then adding instructions only for the failures you actually see. Minimal doesn't mean short. It means nothing unneeded.
:::

## 4. The right information at the right time

*In the article: "Context retrieval and agentic search"*

*Not building agents? You can skim this section of the article. The everyday note below covers what you need.*

There are two ways to give an AI information. You can load it all up front, or you can give the AI a way to find things when it needs them. The article calls the second way **just-in-time** context: the AI keeps lightweight pointers, like file names or links, and opens only what the task needs.

Just-in-time is slower and needs good guidance, so the article also describes a hybrid. Load a little up front, and let the AI explore for the rest. Its advice for choosing is to do the simplest thing that works.

**Read for:** What does the AI keep in context when it works just in time, and what does it leave out?

**In everyday use:** Attaching twenty documents "just in case" is the load-everything approach. Attaching the two that matter, and saying where the rest are, is closer to just in time.

::: For builders
The article uses Claude Code as its example. It loads a project's instruction file up front, then searches files as needed instead of reading the whole codebase. File names, folders, and timestamps act as signals of what matters.
:::

## 5. Long tasks: compaction, notes, and helpers

*In the article: "Context engineering for long-horizon tasks"*

*Not building agents? Read the parts on compaction and note-taking, and skim the part on sub-agents.*

Some tasks run longer than any context can hold. The article gives three ways to handle them.

- **Compaction:** when the context is nearly full, summarize it, keep the important decisions, and start fresh from the summary.
- **Structured notes:** the AI writes notes outside its context, like a to-do list or a notes file, and rereads them later.
- **Sub-agents:** a lead AI hands focused jobs to helpers. Each helper works in a clean context and reports back a short summary.

Each one fits a different kind of task.

**Read for:** Which technique does the article match to which kind of task?

**In everyday use:** Asking a chat to "summarize where we are" and starting a new chat with that summary is compaction by hand. Keeping a running notes document that you share with the AI each session is structured note-taking.

::: For builders
The article's notes example is Claude playing Pokémon: it kept notes on its progress across thousands of steps and picked up where it left off after its context was reset. Sub-agents may use many thousands of tokens each but return summaries of about one to two thousand.
:::

## 6. The one idea to keep

*In the article: "Conclusion"*

The article ends where it began. The job has shifted from writing the perfect prompt to choosing what goes into the AI's limited attention at each step. As models improve, they need less step-by-step direction, but context stays a limited resource worth guarding.

**Read for:** What does the article expect to change as models get smarter, and what does it expect to stay the same?

**In everyday use:** Before you add something to a chat, ask whether it helps the AI with this task. If it doesn't, leave it out.
