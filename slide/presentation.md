# VeggieFriend — Presentation Slides
# For PPT Agent: 5-minute presentation, ~12 slides

---

## INSTRUCTIONS FOR PPT AGENT

- Style: Friendly, colorful, child-oriented palette (amber / green / white)
- Font: Rounded, readable (e.g. Nunito or Poppins)
- Each slide: one clear visual + minimal text (bullet points max 6 words each)
- Speaker notes are provided under each slide for narration
- Include the section label (e.g. "PROBLEM") as a small top-corner tag on relevant slides
- Diagrams: render architecture/flow diagrams as simple box-and-arrow visuals

---

## SLIDE 1 — Title

**Title:** VeggieFriend

**Subtitle:** An AI companion that helps kids befriend vegetables

**Visual:** Cute maitake mushroom character (Maitake) waving, surrounded by colorful vegetables

**Speaker notes:**
Hi everyone. This is VeggieFriend — an app where an AI-powered mushroom character named Maitake helps young children aged 4 to 10 explore and eventually enjoy eating vegetables.

---

## SLIDE 2 — Problem Statement

**Section tag:** PROBLEM

**Title:** Kids and Vegetables Don't Get Along

**Bullets:**
- 50–80% of young children are picky eaters
- Vegetables are the #1 rejected food group
- Forcing or hiding food backfires — creates negative associations
- Parents have few engaging tools to help

**Visual:** Split image — sad child pushing away broccoli on left; happy child with a fun food character on right

**Speaker notes:**
Picky eating is one of the most common challenges parents face. Research shows that forcing children to eat vegetables often makes things worse. What works instead is gradual, repeated, positive exposure — but making that fun and consistent is hard for busy parents to do alone.

---

## SLIDE 3 — The Insight

**Section tag:** PROBLEM

**Title:** Exposure Therapy Works — If It's Fun

**Bullets:**
- Research: 10–15 exposures builds acceptance
- Each step matters: Look → Touch → Smell → Taste
- Positive emotional context is key
- Kids respond to characters and stories

**Visual:** A staircase with steps labeled: Look / Touch / Smell / Tiny Taste / One Bite / Three Bites / Small Serving / Full Serving

**Speaker notes:**
Food science research shows children need repeated, low-pressure exposure before accepting a new food. The key is making each tiny step feel like an achievement. That's exactly what VeggieFriend is designed to do — turn each step into a moment of connection with a character they love.

---

## SLIDE 4 — Why Agents?

**Section tag:** AGENTS

**Title:** Why AI Agents — Not Just a Chatbot

**Bullets:**
- Content must adapt to each friendship level
- Quizzes must be grounded in real vegetable facts
- Dialogue tone shifts from shy stranger → best friend
- Static scripts can't do this — agents can

**Visual:** Three side-by-side speech bubbles showing Maitake's tone at Level 0 ("Um… hi."), Level 4 ("You're so brave!"), Level 7 ("WE'RE BEST FRIENDS FOREVER!!")

**Speaker notes:**
A static chatbot or pre-written script library would need hundreds of variations and couldn't adapt to what a specific child has already tried. Agents solve this by generating contextually appropriate content dynamically — and crucially, by using tools to look up real vegetable facts so quizzes are always accurate.

---

## SLIDE 5 — Agent Roles

**Section tag:** AGENTS

**Title:** Two Agents, One Goal

**Bullets:**
- **Pool Generator** (orchestrator): writes dialogue scripts for the friendship level
- **Quiz Specialist** (sub-agent): looks up real veggie facts → writes one grounded quiz question
- Parent awards XP → friendship grows → agents generate new content

**Visual:** Simple two-box diagram:
```
[ Pool Generator / Orchestrator ]
         |
         | calls when vegetables tried
         ▼
[ Quiz Specialist Sub-Agent ]
         |
         ▼
  get_veggie_fact (MCP tool)
```

**Speaker notes:**
VeggieFriend uses a multi-agent architecture. The orchestrator — the pool generator — writes the main dialogue scripts. When the child has already tried specific vegetables, it delegates quiz creation to a specialist sub-agent. That specialist calls a tool to retrieve real facts, ensuring every quiz question is grounded in truth, not hallucination.

---

## SLIDE 6 — Full Architecture

**Section tag:** ARCHITECTURE

**Title:** System Architecture

**Visual:** Full architecture diagram (boxes and arrows):

```
[ Next.js Frontend ]
    Kid View  |  Parent View
         |
    POST /api/chat
    POST /api/xp
    POST /api/generate-pool
         |
         ▼
[ FastAPI Backend ]  ←── state.json (single-family state)
         |
         ▼
[ Google ADK Agent ]
  Pool Generator (Gemini 2.0 Flash)
  Tools:
    ├── get_greeting(level)       [static Python]
    ├── get_quiz_question(level)  [static Python]
    └── quiz_specialist           [AgentTool → sub-agent]
              |
              └── get_veggie_fact(name)  [MCP tool]
                        |
                        ▼
              [ FastMCP State Server ]
              state.json: XP, history, vegetables tried
```

**Speaker notes:**
The frontend is built in Next.js with two views — one for kids, one for parents. The FastAPI backend manages state in a simple JSON file. The ADK agent uses three tools: two static Python functions for safe pre-approved content, and a sub-agent for dynamic fact-based quizzes via an MCP server.

---

## SLIDE 7 — Friendship System

**Section tag:** ARCHITECTURE

**Title:** 8 Levels of Friendship

**Visual:** Progress bar / level ladder:

| Level | Name | XP | Exposure Task |
|-------|------|----|---------------|
| 0 | Stranger | 0 | Look |
| 1 | Curious | 10 | Touch |
| 2 | Acquaintance | 25 | Smell |
| 3 | New Friend | 45 | Tiny Taste |
| 4 | Friend | 70 | One Bite |
| 5 | Good Friend | 100 | Three Bites |
| 6 | Close Friend | 140 | Small Serving |
| 7 | Best Friend | 190 | Full Serving |

**Speaker notes:**
The friendship system is the heart of VeggieFriend. There are eight levels from total stranger to best friend. Each level unlocks a different exposure task — from simply looking at a vegetable all the way to eating a full serving. Parents award XP when the child completes each step, and the agent generates level-appropriate dialogue and quizzes as the relationship grows.

---

## SLIDE 8 — Demo: Kid View

**Section tag:** DEMO

**Title:** The Kid Experience

**Visual:** Screenshot / mockup of the kid view showing:
- Maitake character in the center
- Dialogue bubble: "Hi, new friend! Ready for a tiny taste adventure?"
- Two choice cards below: "Yes!" / "Maybe later"
- Bottom bar: "Today's challenge: Tiny Taste" + friendship XP bar

**Bullets:**
- Child taps Maitake to chat
- Maitake responds with level-appropriate dialogue
- Choice cards make it interactive
- Today's challenge shown prominently

**Speaker notes:**
This is what the child sees. Maitake greets them with warm, age-appropriate language generated by the AI. The child taps choice cards to respond, and Maitake reacts the same way regardless of which card they pick — removing pressure while keeping engagement high. The friendship bar and today's challenge are always visible at the bottom.

---

## SLIDE 9 — Demo: Quiz in Action

**Section tag:** DEMO

**Title:** Fact-Based Quizzes

**Visual:** Screenshot of a quiz dialogue card:
- Maitake asks: "Which vegetable is purple and shaped like a teardrop?"
- Three choice cards: "Plum" / "Eggplant" / "Grape"
- Correct answer highlight: "Eggplant"
- Reply: "You got it! Eggplants are such a fun purple color, aren't they?"

**Bullets:**
- Unlocks at friendship level 3
- Quiz Specialist agent retrieves real facts via MCP
- Question grounded in actual vegetable data
- Never hallucinates

**Speaker notes:**
Once a child reaches New Friend level, quizzes unlock. This quiz about eggplant was generated live by the quiz specialist sub-agent, which called the get_veggie_fact MCP tool and wrote the question entirely from the returned data. The child learns real facts while having fun.

---

## SLIDE 10 — Demo: Parent View

**Section tag:** DEMO

**Title:** The Parent Experience

**Visual:** Screenshot / mockup of the parent view:
- Current friendship level: "New Friend" with XP bar
- Buttons: [+10 XP — Looked at broccoli] [+10 XP — Touched it] etc.
- Vegetable name input field
- "Award XP" button

**Bullets:**
- Parent witnesses the real-world moment
- Awards XP with the vegetable name
- System generates new content for next session
- No app needed during the meal itself

**Speaker notes:**
The parent view is kept deliberately simple. When a child successfully completes an exposure step in real life — looking at a vegetable, touching it, taking a tiny taste — the parent opens the app and awards XP. They can include the vegetable name, which then unlocks fact-based quiz questions about that specific vegetable in future sessions.

---

## SLIDE 11 — The Build

**Section tag:** THE BUILD

**Title:** Built With a Code Agent, Step by Step

**Visual:** A horizontal workflow diagram with 4 stages connected by arrows:

```
[ spec_draft.md ]
  "Write the vision
   and friendship
   system by hand"
        |
        ▼
[ Plan Mode ]
  "Describe the feature.
   Agent proposes a plan.
   Review & approve."
        |
        ▼
[ Implement & Test ]
  "Agent writes code.
   Run the server.
   Check the result."
        |
        ▼
[ Iterate ]
  "Found a bug or
   new idea? Repeat
   from Plan Mode."
```

**Bullets:**
- Started with a hand-written spec (`spec_draft.md`)
- Used Claude Code's Plan Mode for each feature
- Agent proposed approach → reviewed → approved → implemented
- Tested live (curl, browser) after each step
- Caught and fixed real bugs together (ADK API changes, silent exceptions, quota errors)

**Speaker notes:**
This project was built collaboratively with Claude Code, Anthropic's AI coding agent. I started by writing a spec by hand — the friendship levels, the exposure tasks, the vision. Then for each feature, I described what I wanted in Plan Mode: the agent proposed an implementation approach, I reviewed and approved it, and it wrote the code. I tested each piece live — running the backend, hitting the API, checking the browser — and when things broke, we debugged together. The whole thing was built feature by feature, not all at once. That iterative loop — spec, plan, implement, test, repeat — is what made it possible to build a working multi-agent app quickly.

---

## SLIDE 12 — Closing

**Title:** VeggieFriend

**Subtitle:** One tiny taste at a time.

**Bullets:**
- AI agents make dialogue personal and factual
- Friendship system creates long-term engagement
- Parents stay in control; kids stay curious
- Built with Google ADK + Gemini + MCP

**Visual:** Maitake character giving a thumbs up, surrounded by vegetables with smiling faces

**Speaker notes:**
VeggieFriend shows how AI agents can solve real, human problems that static apps can't — adapting to a child's unique journey, generating grounded quiz content, and growing alongside the friendship. One tiny taste at a time, Maitake helps kids fall in love with vegetables. Thank you.

---

## END OF SLIDES
