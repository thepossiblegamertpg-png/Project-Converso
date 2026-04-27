import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from dataclasses import dataclass
from enum import Enum
import re


class CoherenceLevel(Enum):
    EXCELLENT = 5
    GOOD = 4
    ADEQUATE = 3
    WEAK = 2
    FRAGMENTED = 1


WEAK_POINT_CATALOG = {
    "fragmented": {
        "explanation": "The narrative lacks connective tissue between segments. Ideas jump abruptly without transition phrases.",
        "rhetoric": [
            "Use transition phrases: 'This connects to...', 'Building on that idea...'",
            "Employ signposting: 'First... Second... Finally...'"
        ]
    },
    "topic_drift": {
        "explanation": "The conversation gradually shifts away from the original subject without acknowledgment.",
        "rhetoric": [
            "Periodically return to the central thesis",
            "Use meta-commentary: 'Getting back to our main point...'"
        ]
    },
    "emotional_shift": {
        "explanation": "A sudden change in emotional intensity breaks the narrative's rhythm.",
        "rhetoric": [
            "Signal transitions: 'Despite the seriousness...'",
            "Use contrast conjunctions: 'While this is concerning, we should also consider...'"
        ]
    },
    "emotional_inconsistency": {
        "explanation": "Emotional tone swings dramatically between segments.",
        "rhetoric": [
            "Maintain consistent emotional investment throughout",
            "If calming down, signal: 'Let's take a step back and analyze...'"
        ]
    },
    "digression": {
        "explanation": "A complete departure from the current topic without acknowledgment or connection.",
        "rhetoric": [
            "Use parenthetical acknowledgment: 'As a brief aside... [return]'",
            "Apply the 'So what?' test: if it doesn't matter, don't include it"
        ]
    },
    "ad_hominem": {
        "explanation": "Attacking the person rather than the argument itself.",
        "rhetoric": [
            "Separate the person from the argument: critique ideas, not individuals"
        ]
    },
    "straw_man": {
        "explanation": "Misrepresenting an opposing viewpoint to make it easier to attack.",
        "rhetoric": [
            "Quote opposing views directly before responding"
        ]
    },
    "red_herring": {
        "explanation": "Introducing irrelevant information to divert attention from the original issue.",
        "rhetoric": [
            "Stay disciplined on the core question being debated"
        ]
    },
    "false_dichotomy": {
        "explanation": "Presenting only two options when multiple alternatives exist.",
        "rhetoric": [
            "Expand options: 'There are actually several approaches: A, B, C, and D'"
        ]
    },
    "slippery_slope": {
        "explanation": "Asserting one event will inevitably lead to a chain of negative consequences.",
        "rhetoric": [
            "Provide evidence for each step in the causal sequence"
        ]
    },
    "hasty_generalization": {
        "explanation": "Drawing broad conclusions from limited or anecdotal evidence.",
        "rhetoric": [
            "Qualify claims: 'In some cases...', 'Often...', 'Under certain conditions...'"
        ]
    },
    "overgeneralization": {
        "explanation": "Making sweeping statements when exceptions clearly exist.",
        "rhetoric": [
            "Replace absolutes: 'all' to 'many', 'always' to 'frequently'"
        ]
    },
    "begging_question": {
        "explanation": "Using the conclusion as a premise. The argument assumes what it's trying to prove.",
        "rhetoric": [
            "Identify your core assumption and verify it independently"
        ]
    },
    "circular_reasoning": {
        "explanation": "A conclusion that assumes the very premise it's supposed to prove.",
        "rhetoric": [
            "Find independent support for each claim"
        ]
    },
    "non_sequitur": {
        "explanation": "A conclusion that doesn't logically follow from the premises.",
        "rhetoric": [
            "Map out the logical chain: Premise to Reasoning to Conclusion"
        ]
    },
    "appeal_to_emotion": {
        "explanation": "Using emotional manipulation rather than logical argument.",
        "rhetoric": [
            "Lead with logic, then acknowledge emotion"
        ]
    },
    "appeal_to_authority": {
        "explanation": "Claiming something is true because an authority said so without verifying expertise.",
        "rhetoric": [
            "Verify credentials and provide the reasoning behind the conclusion"
        ]
    },
    "post_hoc": {
        "explanation": "Assuming causation from mere sequence: because B followed A, A caused B.",
        "rhetoric": [
            "Establish actual causation through controlled analysis"
        ]
    },
    "genetic_fallacy": {
        "explanation": "Judging an argument's validity based on its origin rather than content.",
        "rhetoric": [
            "Evaluate arguments on their merits regardless of source"
        ]
    },
    "bandwagon": {
        "explanation": "Claiming something is true because many people believe it.",
        "rhetoric": [
            "Replace 'everyone believes' with 'evidence suggests' or 'research indicates'"
        ]
    },
    "false_equivalence": {
        "explanation": "Presenting two things as equally similar when they differ in important ways.",
        "rhetoric": [
            "Compare genuinely comparable things and acknowledge differences"
        ]
    },
    "unsupported_claim": {
        "explanation": "Making a statement as fact without evidence or logical reasoning.",
        "rhetoric": [
            "Follow every claim with supporting evidence or reasoning"
        ]
    },
    "missing_evidence": {
        "explanation": "Arguments proceed as if certain facts are established when they haven't been.",
        "rhetoric": [
            "Make implicit assumptions explicit: 'Assuming X is true...'"
        ]
    },
    "loaded_language": {
        "explanation": "Using emotionally charged or biased words that presuppose a conclusion.",
        "rhetoric": [
            "Use neutral descriptors instead of emotionally charged terms"
        ]
    },
    "contradiction": {
        "explanation": "Mutually exclusive statements appear in the same argument.",
        "rhetoric": [
            "Review previous statements for consistency"
        ]
    },
    "reductionism": {
        "explanation": "Oversimplifying complex issues by reducing them to a single factor.",
        "rhetoric": [
            "Acknowledge multiple contributing factors"
        ]
    },
    "scapegoating": {
        "explanation": "Blaming a single group for complex problems with multiple causes.",
        "rhetoric": [
            "Identify multiple contributing factors rather than single blame"
        ]
    },
    "whataboutism": {
        "explanation": "Responding to criticism by pointing out flaws in others.",
        "rhetoric": [
            "Address the original criticism before raising other points"
        ]
    }
}


SUBJECT_EMOTIONAL_CONTEXT = {
    "politics": {
        "description": "Political discourse requires careful balance between conviction and respect",
        "emotional_dos": [
            "Express firm beliefs while acknowledging opposing views",
            "Use 'I believe' and 'In my view' to personalize without claiming absolute truth",
            "Show empathy even when disagreeing"
        ],
        "emotional_donts": [
            "Avoid inflammatory language that dehumanizes opponents",
            "Don't equate policies with moral failures of supporters",
            "Steer clear of 'us vs them' framing without nuance"
        ],
        "effective_approaches": [
            "Appeal to shared values: 'We all want a stronger economy'",
            "Use bipartisan language: 'Across the aisle, both sides recognize...'",
            "Ground claims in policy details, not character attacks",
            "Cite non-partisan sources when presenting facts"
        ],
        "sources": [
            "The New Rhetoric (Perelman): Finding common ground",
            "On Political Equality (Robert Dahl): Democratic discourse norms"
        ]
    },
    "technology": {
        "description": "Tech discourse balances innovation enthusiasm with critical assessment",
        "emotional_dos": [
            "Express measured optimism about progress",
            "Acknowledge legitimate concerns about disruption",
            "Present both benefits and risks fairly"
        ],
        "emotional_donts": [
            "Don't oversell technology as a universal solution",
            "Avoid techno-utopian or techno-pessimist extremes",
            "Don't dismiss valid concerns as 'Luddism'"
        ],
        "effective_approaches": [
            "Use specific examples: 'In 2023, automation affected X% of jobs'",
            "Balance optimism with caveat: 'AI can help, but requires oversight'",
            "Distinguish between short-term disruption and long-term benefit",
            "Cite peer-reviewed research, not just industry claims"
        ],
        "sources": [
            "The Ethical Algorithm (Moor & Nissenbaum): Tech ethics",
            "Thinking, Fast and Slow (Kahneman): Cognitive biases in tech adoption"
        ]
    },
    "economy": {
        "description": "Economic discourse requires balancing data with human impact",
        "emotional_dos": [
            "Humanize statistics: 'Workers, not just numbers'",
            "Acknowledge economic uncertainty and trade-offs",
            "Show understanding of different economic situations"
        ],
        "emotional_donts": [
            "Don't reduce complex economics to simple slogans",
            "Avoid treating economic theories as moral verdicts",
            "Don't ignore distributional effects on vulnerable groups"
        ],
        "effective_approaches": [
            "Ground claims in data: 'Since 2010, wage growth has been X%'",
            "Acknowledge trade-offs: 'While X helps A, it may affect B'",
            "Use analogies to make complex ideas accessible",
            "Distinguish between positive economics (what is) and normative (what should be)"
        ],
        "sources": [
            "Capital in the Twenty-First Century (Piketty): Economic rhetoric",
            "Freakonomics (Levitt & Dubner): Making economics accessible"
        ]
    },
    "science": {
        "description": "Scientific discourse requires precision while remaining accessible",
        "emotional_dos": [
            "Express appropriate epistemic humility about evolving knowledge",
            "Distinguish between established consensus and ongoing debate",
            "Show enthusiasm for discovery while acknowledging limitations"
        ],
        "emotional_donts": [
            "Don't overstate certainty beyond what data supports",
            "Avoid dismissing lay concerns as ignorance",
            "Don't use jargon that excludes non-specialists"
        ],
        "effective_approaches": [
            "Cite consensus and note degree of certainty: 'Strong consensus suggests...'",
            "Explain methodology briefly to build credibility",
            "Distinguish correlation from causation explicitly",
            "Use accessible analogies: 'Think of it like...'"
        ],
        "sources": [
            "The Language of Science (Gopen & Swan): Rhetoric of academic writing",
            "A Field Guide to Lies (Tverksy): Evaluating scientific claims"
        ]
    },
    "social": {
        "description": "Social issues require balancing passion with open dialogue",
        "emotional_dos": [
            "Express genuine care for affected communities",
            "Acknowledge complexity and multiple perspectives",
            "Show willingness to learn and update views"
        ],
        "emotional_donts": [
            "Don't equate discussing an issue with attacking those affected",
            "Avoid shutting down dialogue with accusations",
            "Don't generalize experiences across entire groups"
        ],
        "effective_approaches": [
            "Use personal testimonies alongside aggregate data",
            "Acknowledge intersectionality: 'While X affects everyone, it impacts Y more'",
            "Center affected voices without tokenizing",
            "Find shared values beneath surface disagreements"
        ],
        "sources": [
            "The Righteous Mind (Haidt): Moral foundations in social discourse",
            "Stamped from the Beginning (Kendi): Language of race and progress"
        ]
    },
    "health": {
        "description": "Health discourse balances urgency with avoiding panic",
        "emotional_dos": [
            "Express appropriate concern without fear-mongering",
            "Acknowledge uncertainty in medical evidence",
            "Respect personal health decisions while providing information"
        ],
        "emotional_donts": [
            "Don't overstate risks or certainty",
            "Avoid dismissing alternative views as ignorance",
            "Don't medicalize normal human experiences"
        ],
        "effective_approaches": [
            "Cite medical consensus with appropriate caveats",
            "Distinguish between correlation and causation",
            "Present risk in context: 'X in 100,000 versus Y in 100,000'",
            "Respect patient autonomy while providing information"
        ],
        "sources": [
            "On Being a Doctor: Medical humanities and rhetoric",
            "Bad Science (Ben Goldacre): Evaluating health claims"
        ]
    },
    "religion": {
        "description": "Religious discourse requires deep respect and humility",
        "emotional_dos": [
            "Express your views while acknowledging others' sincere beliefs",
            "Seek understanding before debate",
            "Find common ethical ground"
        ],
        "emotional_donts": [
            "Don't mock or dismiss others' sacred beliefs",
            "Avoid conflating religion with political positions",
            "Don't claim to know others' true beliefs"
        ],
        "effective_approaches": [
            "Use inclusive language: 'Many believe...' not 'All reasonable people believe...'",
            "Focus on shared values: 'We all seek meaning and community'",
            "Distinguish between theological claims and ethical conclusions",
            "Engage with strongest version of opposing views"
        ],
        "sources": [
            "The Art of Cross-Examination (Wellman): Respectful religious dialogue",
            "Disagreement (Posner): Epistemic humility in controversial topics"
        ]
    },
    "sports": {
        "description": "Sports discourse celebrates passion while maintaining perspective",
        "emotional_dos": [
            "Express genuine enthusiasm and team loyalty",
            "Acknowledge opponents' strengths",
            "Keep perspective on what's at stake"
        ],
        "emotional_donts": [
            "Don't take sports disagreements personally",
            "Avoid disparaging fans of other teams",
            "Don't let sports emotions bleed into broader discourse"
        ],
        "effective_approaches": [
            "Use specific performance data to support arguments",
            "Acknowledge the role of luck and context in outcomes",
            "Separate player performance from personal character",
            "Keep critiques constructive and informed"
        ],
        "sources": [
            "The Sports Gene (Epstein): Nature vs nurture in athletic debate",
            "Moneyball (Lewis): Data-driven sports analysis"
        ]
    },
    "entertainment": {
        "description": "Entertainment discourse balances opinion with substance",
        "emotional_dos": [
            "Express genuine opinions while acknowledging subjectivity",
            "Engage substantively with content, not just taste",
            "Separate art from artist when appropriate"
        ],
        "emotional_donts": [
            "Don't dismiss differing tastes as wrong",
            "Avoid gatekeeping who can comment on cultural works",
            "Don't let criticism become personal attacks on creators"
        ],
        "effective_approaches": [
            "Ground critiques in specific elements: 'The pacing in Act 2...'",
            "Use comparative analysis: 'Similar to X, this work does Y'",
            "Acknowledge subjective elements: 'While I found X underwhelming...'",
            "Consider cultural and historical context"
        ],
        "sources": [
            "Understanding Movies (Giannetti): Critical analysis framework",
            "The Elements of Style (Strunk): Clear writing applies to reviews"
        ]
    },
    "media": {
        "description": "Media discourse requires distinguishing fact from interpretation",
        "emotional_dos": [
            "Distinguish between news and opinion clearly",
            "Acknowledge biases you hold while evaluating others",
            "Express concerns about media critically, not conspiratorially"
        ],
        "emotional_donts": [
            "Don't dismiss all coverage from a source as fake",
            "Avoid 'both sides' false equivalence when facts are clear",
            "Don't assume malicious intent when incompetence explains errors"
        ],
        "effective_approaches": [
            "Cite specific errors, not general condemnation",
            "Distinguish between bias (slant) and factual errors",
            "Engage with strongest version of coverage you dispute",
            "Apply same scrutiny to friendly sources as hostile ones"
        ],
        "sources": [
            "The Fairness Doctrine (NAB): Historical context on media balance",
            "Merchants of Doubt (Oreskes): Science communication rhetoric"
        ]
    }
}


AUTO_ENHANCEMENT_OPTIONS = {
    "add_bridge": {
        "name": "Add Bridge",
        "description": "Connect your ideas smoothly",
        "templates": [
            "which reminds me of...",
            "speaking of which...",
            "oh and that ties into...",
            "on top of that...",
            "also, related to that...",
            "that actually connects to..."
        ]
    },
    "add_evidence": {
        "name": "Add Evidence",
        "description": "Back it up with something concrete",
        "templates": [
            "I read that...",
            "basically...",
            "there's this study where...",
            "from what I've seen...",
            "like, actually...",
            "from what people are saying..."
        ]
    },
    "soften_claim": {
        "name": "Soften Language",
        "description": "Don't sound too absolute",
        "templates": [
            "kinda...",
            "sort of...",
            "I mean, not gonna lie...",
            "could be wrong but...",
            "feel like...",
            "might be..."
        ]
    },
    "acknowledge_opposition": {
        "name": "Acknowledge Opposition",
        "description": "Show you get the other side",
        "templates": [
            "to be fair though...",
            "I see where you're coming from...",
            "that's a fair point...",
            "but also...",
            "on the flip side...",
            "yeah but also..."
        ]
    },
    "add_transition": {
        "name": "Add Transition",
        "description": "Shift gears naturally",
        "templates": [
            "anyway...",
            "so anyway...",
            "oh wait, also...",
            "that said...",
            "getting back to...",
            "shifting gears..."
        ]
    },
    "add_personal_story": {
        "name": "Add Personal Story",
        "description": "Make it human",
        "templates": [
            "honestly...",
            "story time:...",
            "this one time...",
            "same thing happened to me...",
            "I went through this...",
            "from my own experience..."
        ]
    },
    "add_conclusion": {
        "name": "Wrap It Up",
        "description": "End on a strong note",
        "templates": [
            "so basically...",
            "long story short...",
            "the vibe is...",
            "at the end of the day...",
            "bottom line:...",
            "TL;DR:..."
        ]
    },
    "reframe_neutral": {
        "name": "Calm Down",
        "description": "Tone down the drama",
        "templates": [
            "it is what it is...",
            "that's just how it goes...",
            "could be worse...",
            "not ideal but...",
            "yeah no...",
            "I mean..."
        ]
    },
    "add_definition": {
        "name": "Add Definition",
        "description": "Clarify what you mean",
        "templates": [
            "basically...",
            "I mean...",
            "what I'm saying is...",
            "in plain English...",
            "to break it down...",
            "here's the thing..."
        ]
    },
    "add_stake": {
        "name": "Why It Matters",
        "description": "Show why anyone should care",
        "templates": [
            "the thing is...",
            "why this hits different:...",
            "this is huge because...",
            "here's why we should care...",
            "the real talk:...",
            "what's wild is..."
        ]
    }
}


RHETORIC_CATALOG = {
    "ethos": {
        "title": "Establish Credibility (Ethos)",
        "description": "Build trust through expertise, character, and shared values",
        "techniques": [
            "State your qualifications: 'As someone who has studied...'",
            "Cite sources: 'According to research from...'",
            "Show common ground: 'Like you, I believe...'",
            "Demonstrate fairness: 'On one hand... On the other hand...'"
        ]
    },
    "pathos": {
        "title": "Connect Emotionally (Pathos)",
        "description": "Appeal to audience emotions with stories, values, and vivid language",
        "techniques": [
            "Tell a personal story: 'I remember when...'",
            "Paint a picture: 'Imagine a world where...'",
            "Use inclusive language: 'We all want...'",
            "Appeal to values: 'What kind of society do we want?'"
        ]
    },
    "logos": {
        "title": "Use Logic (Logos)",
        "description": "Support arguments with evidence, reason, and structure",
        "techniques": [
            "Present evidence: 'Studies show that...'",
            "Use syllogisms: 'All X are Y. Z is X. Therefore Z is Y.'",
            "Draw analogies: 'Similarly, in this case...'",
            "Show cause and effect: 'As a result of X, Y occurs...'"
        ]
    },
    "kairos": {
        "title": "Seize the Moment (Kairos)",
        "description": "Make your argument timely and relevant to the current context",
        "techniques": [
            "Acknowledge the moment: 'Right now, we face...'",
            "Reference recent events: 'As we saw in...'",
            "Address urgency: 'The time to act is now...'",
            "Build momentum: 'This is our opportunity to...'"
        ]
    },
    "topos": {
        "title": "Use Common Topics (Topos)",
        "description": "Employ proven argument structures from classical rhetoric",
        "techniques": [
            "Definition: 'What do we mean by...?'",
            "Comparison: 'How does this compare to...?'",
            "Relationship: 'What is the connection between...?'",
            "Circumstance: 'Given these circumstances, what follows?'"
        ]
    },
    "stasis": {
        "title": "Clarify the Issue (Stasis)",
        "description": "Determine what you're actually debating",
        "techniques": [
            "Fact: 'Did this happen?'",
            "Definition: 'What category does this fall under?'",
            "Quality: 'Is this good or bad?'",
            "Policy: 'What should be done about it?'"
        ]
    },
    "progression": {
        "title": "Build Your Case",
        "description": "Structure your argument for maximum persuasive impact",
        "techniques": [
            "State thesis: 'I argue that...'",
            "Acknowledge opposition: 'Some believe... however...'",
            "Present evidence: 'Consider the following...'",
            "Draw conclusion: 'Therefore, we should...'"
        ]
    },
    "refutation": {
        "title": "Address Counterarguments",
        "description": "Pre-empt and rebut opposing views",
        "techniques": [
            "Steel-man: 'Some might argue... and they have a point...'",
            "Concede: 'While X is true, Y is more significant...'",
            "Refute: 'However, this overlooks...'",
            "Redirect: 'The real issue is not X but Y...'"
        ]
    },
    "amplification": {
        "title": "Amplify Your Message",
        "description": "Make your key points more impactful through repetition and emphasis",
        "techniques": [
            "Repeat key phrases: 'Justice. Not just any justice, but justice for all.'",
            "Use triads: 'We will fight for liberty, equality, and fraternity.'",
            "Build intensity: 'This is wrong. This is unjust. This must end.'",
            "Use contrast: 'Not the few, but the many. Not the powerful, but the people.'"
        ]
    },
    "delivery": {
        "title": "Delivery Techniques",
        "description": "How you say it matters as much as what you say",
        "techniques": [
            "Pace yourself: Pause after key points",
            "Vary tone: Shift between analytical and passionate",
            "Use silence: Let important statements breathe",
            "Eye contact: Connect with your audience"
        ]
    }
}


DBT_CATALOG = {
    "mindfulness": {
        "title": "Mindfulness (DBT)",
        "description": "Stay present and observe without judgment",
        "techniques": [
            "Notice what you're feeling without reacting immediately",
            "Use 'wise mind' - balance emotion and reason",
            "Focus on 'what' and 'how': What happened? How am I responding?",
            "Practice 'non-judgmental observation' - describe facts without labeling",
            "Use 'half-smile' and 'willing hands' to ground yourself"
        ],
        "casual_techniques": [
            "pause and actually think before responding",
            "take a breath - like literally just breathe",
            "notice what you're feeling without spiraling",
            "stay with what actually happened, not the story in your head"
        ]
    },
    "distress_tolerance": {
        "title": "Distress Tolerance (DBT)",
        "description": "Get through difficult moments without making things worse",
        "techniques": [
            "Use TIPP: Temperature (ice water), Intense exercise, Paced breathing, Progressive relaxation",
            "Self-soothe with the 5-4-3-2-1 technique: 5 things you see, 4 you hear, 3 you feel, 2 you smell, 1 you taste",
            "Radical acceptance: Acknowledge reality without fighting it",
            "Pros and cons: List what helps vs hurts before acting",
            "Use 'IMPROVE': Imagery, Meaning, Prayer, Relaxation, One thing in moment, Vacation, Encouragement"
        ],
        "casual_techniques": [
            "ride it out - this feeling won't last forever",
            "it's okay to step back and come back later",
            "sometimes you just gotta sit with the discomfort",
            "name it to tame it: 'I'm getting frustrated' - helps you see it"
        ]
    },
    "emotion_regulation": {
        "title": "Emotion Regulation (DBT)",
        "description": "Understand and change how you feel",
        "techniques": [
            "Identify emotions: Name what you're feeling precisely",
            "Check the facts: Does the emotion fit the situation?",
            "Opposite action: Act opposite to the emotion if it's unwarranted",
            "Reduce vulnerability: Sleep, food, exercise, substances matter",
            "Build positive experiences: Schedule pleasant activities"
        ],
        "casual_techniques": [
            "ask yourself - is this feeling actually about this thing?",
            "sometimes you're mad about X but it's really Y",
            "take care of the basics - sleep, food, water - they matter",
            "do something nice for yourself, even small"
        ]
    },
    "interpersonal": {
        "title": "Interpersonal Effectiveness (DBT)",
        "description": "Communicate well while staying true to yourself",
        "techniques": [
            "DEAR MAN: Describe, Express, Assert, Reinforce, Mindful, Appear confident, Negotiate",
            "GIVE: Gentle, Interested, Validate, Easy manner",
            "FAST: Fair, no Apologies, Stick to values, Truthful",
            "Use 'I' statements: 'I feel... when you...'",
            "Validate before requesting: 'I understand... and I need...'"
        ],
        "casual_techniques": [
            "say what you actually need, not just what you want",
            "check if you're being fair to the other person too",
            "sometimes just 'I hear you' goes a long way",
            "don't sacrifice your values just to avoid conflict"
        ]
    }
}


DBT_WEAKNESS_DETECTION = {
    "emotional_jumping": {
        "explanation": "Reacting emotionally without pausing to observe first",
        "dbt_skill": "mindfulness",
        "fix": "Take a breath. Notice the emotion before responding."
    },
    "black_and_white": {
        "explanation": "Thinking in extremes - everything is all good or all bad",
        "dbt_skill": "emotion_regulation",
        "fix": "Look for the middle ground. Things are rarely all-or-nothing."
    },
    "validation_missing": {
        "explanation": "Dismissing others' feelings instead of acknowledging them",
        "dbt_skill": "interpersonal",
        "fix": "Try: 'I can see why you'd feel that way' - even if you disagree."
    },
    "crisis_escalation": {
        "explanation": "Escalating instead of de-escalating during conflict",
        "dbt_skill": "distress_tolerance",
        "fix": "Use TIPP: Temperature, Intense exercise, Paced breathing, Pausing."
    },
    "fact_emotion_blur": {
        "explanation": "Treating emotional reactions as facts",
        "dbt_skill": "emotion_regulation",
        "fix": "Ask: 'What are the facts? How am I interpreting this?'"
    },
    "relationship_destroying": {
        "explanation": "Saying things in conflict that damage relationships",
        "dbt_skill": "interpersonal",
        "fix": "Use DEAR MAN: Describe, Express, Assert, Reinforce, stay Mindful."
    },
    "impulse_reacting": {
        "explanation": "Acting on impulse without considering consequences",
        "dbt_skill": "distress_tolerance",
        "fix": "Pause. Pros and cons. Ride the wave - urges pass."
    },
    "invalidating_self": {
        "explanation": "Dismissing your own valid emotions",
        "dbt_skill": "mindfulness",
        "fix": "Your feelings are valid. Observe without judgment."
    },
    "other_invalidating": {
        "explanation": "Telling others their feelings are wrong or invalid",
        "dbt_skill": "interpersonal",
        "fix": "Feelings aren't right or wrong - they're just feelings."
    },
    "avoidance_pattern": {
        "explanation": "Avoiding difficult conversations instead of facing them",
        "dbt_skill": "distress_tolerance",
        "fix": "You can tolerate this. Address it head-on when ready."
    }
}


PSYCHOLOGY_CATALOG = {
    "projection": {
        "title": "Projection Detection",
        "description": "When people attribute their own feelings to others",
        "patterns": [
            "They're angry - might be feeling angry themselves",
            "They're just doing this for attention - might be seeking attention",
            "They think they're better than everyone - self-worth concerns",
            "Everyone's out to get me - feeling targeted",
            "They're just jealous - projection of own jealousy",
            "Nobody likes me - own feelings of rejection"
        ],
        "source": "Freud: Defense Mechanisms; Projective Identification (Kernberg)"
    },
    "deflection": {
        "title": "Deflection & Diversion",
        "description": "Avoiding the actual topic by redirecting",
        "patterns": [
            "What about when YOU did X?",
            "At least I don't...",
            "You're just saying that because...",
            "That's not the point"
        ],
        "source": "Watzlawick: Pragmatics of Human Communication"
    },
    "gaslighting": {
        "title": "Gaslighting Patterns",
        "description": "Making someone question their own reality",
        "patterns": [
            "I never said that",
            "You're overreacting",
            "You're crazy",
            "That didn't happen"
        ],
        "source": "Stark: Gaslighting"
    },
    "word_repeater": {
        "title": "Keyword Repeater",
        "description": "Repeating words as a power move or processing issue",
        "patterns": [
            "Calm down, calm down",
            "Respect, respect, respect",
            "The facts, the facts",
            "Believe me, believe me"
        ],
        "source": "Lakoff: Don't Think of an Elephant"
    },
    "question_as_statement": {
        "title": "Rhetorical Questions",
        "description": "Questions used as accusations or control",
        "patterns": [
            "Do you really think that's smart?",
            "Why would anyone do that?",
            "What's your problem?",
            "Are you serious?"
        ],
        "source": "Berger: Books"
    }
}


AGENDA_DETECTION = {
    "control": {
        "agenda": "Control",
        "indicators": [
            "you should", "you need to", "have to", "must", "mustn't",
            "the right way", "correct way", "proper", "following orders"
        ],
        "description": "Trying to control behavior or decisions",
        "source": "Brené Brown: Daring Greatly"
    },
    "validation_seeking": {
        "agenda": "Validation",
        "indicators": [
            "right?", "you agree?", "makes sense?", "doesn't it?",
            "i'm right?", "you see?", "you know?"
        ],
        "description": "Seeking approval or agreement",
        "source": "Lerner: The Dance of Anger"
    },
    "defensive": {
        "agenda": "Defensive",
        "indicators": [
            "i didn't", "that's not what i said", "you're twisting my words",
            "but i", "i was just", "i didn't mean"
        ],
        "description": "Protecting self from criticism",
        "source": "Gibson: Interpersonal Communication"
    },
    "manipulative": {
        "agenda": "Manipulative",
        "indicators": [
            "if you loved me", "real friends would", "anyone would",
            "any reasonable person", "obviously", "everyone knows"
        ],
        "description": "Using guilt or social pressure",
        "source": "Cialdini: Influence"
    },
    "dominance": {
        "agenda": "Dominance",
        "indicators": [
            "i'm the one who", "let me tell you", "as i said",
            "clearly", "obviously", "the fact is", "statistically"
        ],
        "description": "Establishing authority or one-upmanship",
        "source": "Tavris: Anger"
    },
    "victim": {
        "agenda": "Victimhood",
        "indicators": [
            "nobody understands", "you don't know what it's like",
            "i've tried everything", "no one helps", "it's always me"
        ],
        "description": "Seeking sympathy or avoiding responsibility",
        "source": "Karpman: Drama Triangle"
    },
    "withdrawal": {
        "agenda": "Withdrawal",
        "indicators": [
            "whatever", "i don't care", "fine", "do what you want",
            "i don't know", "i don't matter", "nevermind"
        ],
        "description": "Emotional withdrawal or passive resistance",
        "source": "Gottman: The Four Horsemen"
    }
}


PSYCH_SOURCES = [
    "Freud: Defense Mechanisms",
    "Carl Rogers: Person-Centered Therapy",
    "Brené Brown: Daring Greatly",
    "Erik Erikson: Psychosocial Development",
    "John Bowlby: Attachment Theory",
    "George Lakoff: Metaphors We Live By",
    "Robert Cialdini: Influence",
    "John Gottman: The Four Horsemen",
    "David Karpman: Drama Triangle",
    "Harriet Lerner: The Dance of Anger",
    "Susan Forward: Toxic Parents",
    "Watzlawick: Pragmatics of Human Communication",
    "Irvin Yalom: Existential Psychotherapy",
    "Alfred Adler: Individual Psychology",
    "Peter Berger:Invitation to Sociology"
]


SUBTEXTS_DETECTION = {
    "表面上": {
        "indicators": ["actually", "really", "in fact", "the truth is", "honestly"],
        "hidden_meaning": "There's a contrast being set up - what follows contradicts what was said",
        "source": "Lakoff: Don't Think of an Elephant"
    },
    "hidden_accusation": {
        "indicators": ["that's interesting", "that's nice", "wow", "good for you"],
        "hidden_meaning": "Dismissive or sarcastic - actual meaning is opposite",
        "source": "Gottman: The Four Horsemen"
    },
    "guilt_trip": {
        "indicators": ["after everything i've done", "i've sacrificed", "you could at least", "i guess"],
        "hidden_meaning": "Using guilt to control behavior",
        "source": "Lerner: The Dance of Anger"
    },
    "false_humble": {
        "indicators": ["i'm just saying", "i could be wrong", "maybe it's just me", "i'm no expert"],
        "hidden_meaning": "Feigning humility while making a point - often followed by strong opinion",
        "source": "Tavris: Anger"
    },
    "concern_troll": {
        "indicators": ["i'm just worried", "for your own good", "i'm just being honest", "someone has to say"],
        "hidden_meaning": "Criticism disguised as concern",
        "source": "Forward: Toxic Parents"
    }
}


RHETORIC_TIPS_BY_WEAKNESS = {
    "loaded_language": [
        "Substitute neutral terms: 'regrettable' instead of 'disaster'",
        "Let facts speak: Remove evaluative language and let evidence conclude",
        "Use precision: '15% increase' instead of 'massive surge'"
    ],
    "overgeneralization": [
        "Add qualifiers: 'In some cases' or 'Often' instead of 'always'",
        "Cite statistics: '78% of studies show...'",
        "Acknowledge exceptions: 'While most agree, some argue...'"
    ],
    "unsupported_claim": [
        "Provide evidence: 'According to [source]...'",
        "Give examples: 'For instance...' or 'Consider...'",
        "Use testimony: 'Dr. X argues that...'"
    ],
    "digression": [
        "Bridge back: 'This relates to our point because...'",
        "Acknowledge and return: 'Setting that aside, let's return to...'",
        "Use parenthetical: 'By the way (back to our topic)...'"
    ],
    "topic_drift": [
        "Return to thesis: 'Getting back to my main point...'",
        "Create a roadmap: 'I've covered X and Y. Now for Z.'",
        "Link tangents: 'This connects to our earlier discussion...'"
    ],
    "emotional_shift": [
        "Signal transitions: 'While this is concerning, let's stay measured...'",
        "Balance emotion with logic: 'I feel strongly about this AND the evidence shows...'",
        "Use grounding phrases: 'Let's take a step back and examine...'"
    ],
    "fragmented": [
        "Use transitions: 'Furthermore...' or 'Building on that...'",
        "Repeat key terms to maintain continuity",
        "Create signposts: 'First... Second... Finally...'"
    ],
    "circular_reasoning": [
        "Find external evidence: 'Independent sources confirm...'",
        "Restate with different words to expose the loop",
        "Use third-party verification: 'This is confirmed by...'"
    ],
    "non_sequitur": [
        "Map the logic: 'X leads to Y because...'",
        "Fill the gap: 'The missing link is...'",
        "Test each step: 'First we must establish...'"
    ],
    "ad_hominem": [
        "Redirect: 'Setting aside personalities, let's examine...'",
        "Focus on evidence: 'Regardless of who said it, the data shows...'",
        "Separate person from argument: 'I respect you, but I disagree because...'"
    ],
    "straw_man": [
        "Quote accurately: 'As you said, \"...\"'",
        "Represent fairly: 'If I understand correctly...'",
        "Seek clarification: 'Are you saying that...?'"
    ],
    "false_dichotomy": [
        "Expand options: 'Beyond A and B, there's C...'",
        "Show spectrum: 'Rather than black or white, there's a range...'",
        "Challenge binary: 'This is a false choice because...'"
    ],
    "slippery_slope": [
        "Provide evidence for each step",
        "Show alternative outcomes",
        "Use hedging: 'This could potentially lead to...'"
    ],
    "bandwagon": [
        "Replace with evidence: 'Regardless of popularity, research shows...'",
        "Use expert consensus over majority opinion",
        "Distinguish 'is' from 'ought'"
    ],
    "appeal_to_emotion": [
        "Follow feelings with facts: 'I understand this is moving, AND the data confirms...'",
        "Use emotion to motivate, not persuade",
        "Balance heart and head"
    ],
    "appeal_to_authority": [
        "Verify expertise: 'Dr. X is a leading researcher in... (cite credentials)'",
        "Show reasoning: 'Dr. X argues this because...'",
        "Acknowledge dissent: 'While some experts disagree...'"
    ]
}


@dataclass
class Utterance:
    text: str
    keywords: list
    subject: str
    emotional_tone: float
    claims: list
    loaded_terms: list
    timestamp: int = 0


class ConversationAnalyzer:
    def __init__(self):
        self.utterances: list[Utterance] = []
        self.transitions: list[dict] = []
        self.weak_points: list[dict] = []
        
        self._common_words = set([
            'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'must', 'shall', 'can', 'need', 'dare',
            'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from', 'as',
            'into', 'through', 'during', 'before', 'after', 'above', 'below',
            'i', 'you', 'he', 'she', 'it', 'we', 'they', 'what', 'which',
            'who', 'whom', 'this', 'that', 'these', 'those', 'am', 'and',
            'but', 'or', 'if', 'because', 'so', 'not', 'no', 'all', 'any',
            'there', 'here', 'when', 'where', 'why', 'how', 'very', 'just',
            'about', 'also', 'then', 'than', 'too', 'only', 'own', 'same',
            'more', 'some', 'most', 'such', 'even', 'out', 'up', 'down',
            'back', 'get', 'got', 'go', 'going', 'thing', 'things', 'way',
            'their', 'them', 'his', 'her', 'its', 'our', 'your', 'my'
        ])
        
        self._subject_patterns = {
            'politics': ['government', 'policy', 'politician', 'vote', 'election', 'democrat', 'republican', 'congress', 'senate', 'president', 'law', 'tax', 'rights', 'freedom', 'political', 'party', 'campaign', 'candidate', 'voter'],
            'technology': ['computer', 'software', 'internet', 'ai', 'tech', 'digital', 'data', 'app', 'code', 'algorithm', 'device', 'phone', 'online', 'cyber', 'machine learning', 'automation'],
            'economy': ['money', 'economy', 'job', 'market', 'stock', 'trade', 'business', 'company', 'work', 'salary', 'wage', 'profit', 'bank', 'financial', 'investment', 'cost', 'price', 'inflation'],
            'science': ['research', 'study', 'scientist', 'experiment', 'data', 'theory', 'evidence', 'climate', 'environment', 'medical', 'disease', 'vaccine', 'biology', 'physics', 'chemical'],
            'social': ['society', 'community', 'culture', 'family', 'education', 'school', 'student', 'race', 'gender', 'discrimination', 'inequality', 'justice', 'crime', 'police', 'prison', 'immigration'],
            'health': ['health', 'medical', 'doctor', 'hospital', 'disease', 'sick', 'wellness', 'mental', 'therapy', 'treatment', 'patient', 'insurance', 'healthcare'],
            'religion': ['god', 'faith', 'church', 'religion', 'belief', 'spiritual', 'bible', 'christian', 'muslim', 'jewish', 'atheist', 'pray', 'soul', 'spirit'],
            'sports': ['team', 'player', 'game', 'score', 'coach', 'championship', 'league', 'athlete', 'football', 'basketball', 'baseball', 'soccer', 'sport', 'win', 'lose'],
            'entertainment': ['movie', 'film', 'music', 'actor', 'celebrity', 'star', 'show', 'television', 'artist', 'song', 'band', 'concert', 'director', 'celebrity'],
            'media': ['news', 'media', 'journalist', 'reporter', 'fake news', 'press', 'broadcast', 'social media', 'twitter', 'facebook', 'youtube', 'tiktok', 'newspaper']
        }

    def _extract_keywords(self, text: str) -> list:
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        return [w for w in words if w not in self._common_words][:8]

    def _detect_claims(self, text: str) -> list:
        claims = []
        sentences = re.split(r'[.!?]+', text)
        assertion_words = ['is', 'are', 'was', 'were', 'will', 'should', 'must', 'need', 'have', 'has', 'had', 'cannot', "can't", "won't"]
        for sent in sentences:
            sent = sent.strip()
            if sent and any(word in sent.lower() for word in assertion_words):
                if len(sent) > 15:
                    claims.append(sent)
        return claims[:2]

    def _detect_loaded_terms(self, text: str) -> list:
        loaded = [
            'all', 'every', 'never', 'always', 'everyone', 'nobody', 'disaster', 'catastrophe',
            'terrible', 'horrible', 'evil', 'corrupt', 'criminal', 'stupid', 'idiot', 'moron',
            'liar', 'fraud', 'scam', 'rigged', 'fake', 'hoax', 'propaganda', 'brainwashed',
            'radical', 'extremist', 'terrorist', 'fascist', 'nazi', 'communist', 'libtard',
            'demon', 'angel', 'hero', 'villain', 'monster', 'savior', 'traitor', 'lying'
        ]
        text_lower = text.lower()
        found = [word for word in loaded if word in text_lower]
        return found[:4]

    def _detect_logical_fallacy(self, text: str) -> str:
        text_lower = text.lower()
        
        if (' all ' in text_lower or text_lower.startswith('all ')) and len(text) < 100:
            return "overgeneralization"
        if ' everyone ' in text_lower or ' nobody ' in text_lower:
            return "overgeneralization"
        
        phrases = [
            ('because', 'therefore'), ('if', 'then'), ('means', 'causes'),
            ('proves', 'true'), ('establishes', 'fact')
        ]
        
        words = text_lower.split()
        if len(words) > 3:
            for i, word in enumerate(words):
                if word in ['every', 'all', 'always', 'never'] and i < len(words) - 2:
                    return "overgeneralization"
        
        return ""

    def _detect_subject(self, text: str, keywords: list) -> str:
        text_lower = text.lower()
        
        subject_scores = {}
        for subject, patterns in self._subject_patterns.items():
            score = 0
            for pattern in patterns:
                if pattern in text_lower:
                    score += 2
                if pattern in keywords:
                    score += 3
            if score > 0:
                subject_scores[subject] = score
        
        if subject_scores:
            best_subject = max(subject_scores.items(), key=lambda x: x[1])[0]
            if subject_scores[best_subject] >= 3:
                return best_subject
        
        named_entities = re.findall(r'\b[A-Z][a-z]+\s[A-Z][a-z]+\b', text)
        if named_entities:
            return f"specific: {named_entities[0]}"
        
        question_words = ['who', 'what', 'where', 'when', 'why', 'how']
        words = text_lower.split()
        for q in question_words:
            if q in words[:5]:
                idx = words.index(q)
                if idx + 1 < len(words):
                    target = words[idx + 1]
                    if target not in self._common_words and len(target) > 3:
                        return f"topic: {target}"
        
        return "general"

    def add_utterance(self, text: str, emotional_tone: float = 0.5):
        text = text.strip()
        if not text:
            return
            
        keywords = self._extract_keywords(text)
        claims = self._detect_claims(text)
        loaded = self._detect_loaded_terms(text)
        fallacy = self._detect_logical_fallacy(text)
        subject = self._detect_subject(text, keywords)
        
        utterance = Utterance(
            text=text,
            keywords=keywords,
            subject=subject,
            emotional_tone=emotional_tone,
            claims=claims,
            loaded_terms=loaded,
            timestamp=len(self.utterances)
        )
        self.utterances.append(utterance)
        
        if len(self.utterances) > 1:
            self._analyze_last_transition()
        
        self._detect_weak_points()

    def _analyze_last_transition(self):
        if len(self.utterances) < 2:
            return
            
        prev = self.utterances[-2]
        curr = self.utterances[-1]
        
        prev_kw = set(prev.keywords)
        curr_kw = set(curr.keywords)
        overlap = len(prev_kw & curr_kw)
        
        if prev_kw and curr_kw:
            keyword_score = overlap / max(len(prev_kw), len(curr_kw))
        else:
            keyword_score = 0
            
        subject_match = overlap / max(len(prev_kw | curr_kw), 1) if (prev_kw | curr_kw) else 0
        emotional_delta = abs(prev.emotional_tone - curr.emotional_tone)
        
        coherence = (subject_match * 0.4 + keyword_score * 0.4 - emotional_delta * 0.2)
        coherence = max(0.0, min(1.0, coherence))
        
        reasons = []
        if overlap == 0 and prev_kw and curr_kw:
            reasons.append("No keyword overlap - possible digression")
        if emotional_delta > 0.4:
            reasons.append(f"Emotional shift: {emotional_delta:.2f}")
        if overlap > 0:
            reasons.append(f"Shared: {prev_kw & curr_kw}")
            
        is_weak = coherence < 0.4 or emotional_delta > 0.6
        
        self.transitions.append({
            "from": prev.text[:60] + "..." if len(prev.text) > 60 else prev.text,
            "to": curr.text[:60] + "..." if len(curr.text) > 60 else curr.text,
            "from_idx": len(self.utterances) - 2,
            "to_idx": len(self.utterances) - 1,
            "coherence": coherence,
            "keyword_overlap": overlap,
            "emotional_delta": emotional_delta,
            "reasons": reasons,
            "is_weak": is_weak
        })

    def _detect_weak_points(self):
        self.weak_points = []
        
        for i, utt in enumerate(self.utterances):
            if utt.loaded_terms and len(utt.loaded_terms) >= 2:
                catalog = WEAK_POINT_CATALOG.get("loaded_language", {})
                self.weak_points.append({
                    "position": i,
                    "text": utt.text[:60] + "..." if len(utt.text) > 60 else utt.text,
                    "issue_type": "loaded_language",
                    "severity": 0.3,
                    "explanation": catalog.get("explanation", ""),
                    "rhetoric": catalog.get("rhetoric", [])[:2]
                })
                
            if utt.claims:
                for claim in utt.claims[:1]:
                    claim_lower = claim.lower()
                    if any(abs in claim_lower for abs in [' all ', 'every ', ' never ', 'always ']):
                        catalog = WEAK_POINT_CATALOG.get("overgeneralization", {})
                        self.weak_points.append({
                            "position": i,
                            "text": claim[:60] + "..." if len(claim) > 60 else claim,
                            "issue_type": "overgeneralization",
                            "severity": 0.35,
                            "explanation": catalog.get("explanation", ""),
                            "rhetoric": catalog.get("rhetoric", [])[:2]
                        })
            
            text_lower = utt.text.lower()
            
            emotional_triggers = ['hate', 'furious', 'rage', 'destroy', 'worst', 'terrible', 'horrible', 'can\'t stand', 'end of the world']
            if any(trigger in text_lower for trigger in emotional_triggers) and utt.emotional_tone > 0.7:
                dbt = DBT_WEAKNESS_DETECTION.get("emotional_jumping", {})
                self.weak_points.append({
                    "position": i,
                    "text": utt.text[:60] + "..." if len(utt.text) > 60 else utt.text,
                    "issue_type": "DBT: Emotional Jumping",
                    "severity": 0.5,
                    "explanation": dbt.get("explanation", ""),
                    "rhetoric": [dbt.get("fix", "")]
                })
            
            extreme_words = ['always', 'never', 'everyone', 'nobody', 'totally', 'completely', 'absolutely', 'whole', 'entire']
            if any(word in text_lower for word in extreme_words):
                dbt = DBT_WEAKNESS_DETECTION.get("black_and_white", {})
                self.weak_points.append({
                    "position": i,
                    "text": utt.text[:60] + "..." if len(utt.text) > 60 else utt.text,
                    "issue_type": "DBT: Black & White Thinking",
                    "severity": 0.35,
                    "explanation": dbt.get("explanation", ""),
                    "rhetoric": [dbt.get("fix", "")]
                })
            
            dismiss_words = ['you\'re wrong', 'that\'s stupid', 'that\'s crazy', 'no reason', 'you shouldn\'t feel', 'there\'s no reason to']
            if any(word in text_lower for word in dismiss_words):
                dbt = DBT_WEAKNESS_DETECTION.get("other_invalidating", {})
                self.weak_points.append({
                    "position": i,
                    "text": utt.text[:60] + "..." if len(utt.text) > 60 else utt.text,
                    "issue_type": "DBT: Invalidating Others",
                    "severity": 0.45,
                    "explanation": dbt.get("explanation", ""),
                    "rhetoric": [dbt.get("fix", "")]
                })
            
            self_dismiss = ['i\'m stupid', 'i\'m an idiot', 'i\'m overreacting', 'i shouldn\'t feel', 'my feelings are wrong', 'i\'m being dramatic']
            if any(phrase in text_lower for phrase in self_dismiss):
                dbt = DBT_WEAKNESS_DETECTION.get("invalidating_self", {})
                self.weak_points.append({
                    "position": i,
                    "text": utt.text[:60] + "..." if len(utt.text) > 60 else utt.text,
                    "issue_type": "DBT: Self-Invalidation",
                    "severity": 0.4,
                    "explanation": dbt.get("explanation", ""),
                    "rhetoric": [dbt.get("fix", "")]
                })
        
        for trans in self.transitions:
            if trans["is_weak"]:
                if trans["keyword_overlap"] == 0:
                    catalog = WEAK_POINT_CATALOG.get("digression", {})
                    self.weak_points.append({
                        "position": trans["to_idx"],
                        "text": trans["to"],
                        "issue_type": "digression",
                        "severity": 0.4,
                        "explanation": catalog.get("explanation", ""),
                        "rhetoric": catalog.get("rhetoric", [])[:2]
                    })
                elif trans["emotional_delta"] > 0.5:
                    catalog = WEAK_POINT_CATALOG.get("emotional_inconsistency", {})
                    self.weak_points.append({
                        "position": trans["to_idx"],
                        "text": trans["to"],
                        "issue_type": "emotional_shift",
                        "severity": trans["emotional_delta"] * 0.5,
                        "explanation": catalog.get("explanation", ""),
                        "rhetoric": catalog.get("rhetoric", [])[:2]
                    })
                else:
                    catalog = WEAK_POINT_CATALOG.get("topic_drift", {})
                    self.weak_points.append({
                        "position": trans["to_idx"],
                        "text": trans["to"],
                        "issue_type": "topic_drift",
                        "severity": 0.3,
                        "explanation": catalog.get("explanation", ""),
                        "rhetoric": catalog.get("rhetoric", [])[:2]
                    })

    def get_summary(self) -> dict:
        if not self.utterances:
            return {"status": "empty"}
        
        avg_emotion = sum(u.emotional_tone for u in self.utterances) / len(self.utterances)
        
        if self.transitions:
            avg_coherence = sum(t["coherence"] for t in self.transitions) / len(self.transitions)
        else:
            avg_coherence = 1.0
            
        return {
            "total_utterances": len(self.utterances),
            "average_coherence": round(avg_coherence, 2),
            "coherence_level": CoherenceLevel(max(1, min(5, int(avg_coherence * 5)))).name,
            "weak_points_found": len(self.weak_points),
            "average_emotion": round(avg_emotion, 2),
            "transitions_analyzed": len(self.transitions)
        }

    def clear(self):
        self.utterances = []
        self.transitions = []
        self.weak_points = []
    
    def get_meta_analysis(self) -> dict:
        if not self.utterances:
            return {"status": "empty"}
        
        patterns = self._detect_conversational_patterns()
        memetics = self._analyze_memetics()
        projections = self._detect_projections()
        agendas = self._detect_agendas()
        subtexts = self._detect_subtexts()
        
        return {
            "patterns": patterns,
            "memetics": memetics,
            "projections": projections,
            "agendas": agendas,
            "subtexts": subtexts,
            "conversation_style": self._analyze_conversation_style(),
            "power_dynamics": self._analyze_power_dynamics(),
            "engagement_indicators": self._analyze_engagement()
        }
    
    def _detect_conversational_patterns(self) -> list:
        patterns = []
        
        if len(self.utterances) < 3:
            return patterns
        
        lengths = [len(u.text.split()) for u in self.utterances]
        avg_len = sum(lengths) / len(lengths)
        
        if max(lengths) > avg_len * 2:
            patterns.append({
                "type": "length_variance",
                "description": "Some statements are much longer than others - possible info dump or overshare",
                "casual_tip": "Match the other person's length - if they're giving short answers, keep it brief"
            })
        
        if lengths == sorted(lengths):
            patterns.append({
                "type": "escalating_detail",
                "description": "Each statement is getting longer - you're building up to something",
                "casual_tip": "You're on a roll, but check if they're still tracking"
            })
        
        emotional_arc = [u.emotional_tone for u in self.utterances]
        if len(emotional_arc) >= 3:
            if emotional_arc[-1] > emotional_arc[0] + 0.3:
                patterns.append({
                    "type": "emotional_building",
                    "description": "Emotional intensity is increasing over time",
                    "casual_tip": "Things are getting heated - maybe take a breath before continuing"
                })
            elif emotional_arc[-1] < emotional_arc[0] - 0.3:
                patterns.append({
                    "type": "emotional_cooling",
                    "description": "Emotional intensity is decreasing - possibly de-escalating or losing interest",
                    "casual_tip": "Tone it down or pick up the energy - might be losing them"
                })
        
        questions = sum(1 for u in self.utterances if '?' in u.text)
        if questions > len(self.utterances) * 0.4:
            patterns.append({
                "type": "question_heavy",
                "description": "You're asking a lot of questions - might feel like an interrogation",
                "casual_tip": "Mix in some statements, not just questions"
            })
        
        declaratives = sum(1 for u in self.utterances if u.text.endswith('.') or u.text.endswith('!'))
        if declaratives > len(self.utterances) * 0.8:
            patterns.append({
                "type": "declarative_heavy",
                "description": "You're making a lot of statements without inviting response",
                "casual_tip": "Add some questions or 'what do you think?' to keep it flowing"
            })
        
        keywords_used = {}
        for u in self.utterances:
            for kw in u.keywords:
                keywords_used[kw] = keywords_used.get(kw, 0) + 1
        
        repeated = {k: v for k, v in keywords_used.items() if v >= 2}
        if repeated and len(self.utterances) > 4:
            patterns.append({
                "type": "keyword_hashing",
                "description": f"You're circling back to: {', '.join(list(repeated.keys())[:3])}",
                "casual_tip": "You keep bringing these up - is there something specific there?"
            })
        
        return patterns
    
    def _analyze_memetics(self) -> list:
        memetics = []
        
        if len(self.utterances) < 3:
            return memetics
        
        all_text = ' '.join(u.text.lower() for u in self.utterances)
        
        meme_indicators = [
            ('but why', 'the "but why" loop - over-explaining or not accepting answers'),
            ('exactly', 'absolute agreement - could be echo chamber forming'),
            ('obviously', 'assuming everyone agrees - might alienate those who don\'t'),
            ('literally', 'intensifier spam - losing meaning through overuse'),
            ('basically', 'casual filler - might undermine credibility if overused'),
            ('actually', 'correction mode - might feel like you\'re always one-upping'),
            ('honestly', 'claim padding - signals distrust of your own words'),
            ('seriously', 'intensity spike - check if matching others\' energy'),
            ('anyway', 'dismissal mode - might be shutting down topics'),
            ('whatever', 'defeat signal - could signal giving up or shutting down'),
        ]
        
        for phrase, analysis in meme_indicators:
            if phrase in all_text:
                count = all_text.count(phrase)
                memetics.append({
                    "meme": phrase,
                    "count": count,
                    "analysis": analysis,
                    "tip": "Try dropping these and just say what you mean"
                })
        
        word_repetition = []
        words = all_text.split()
        seen = {}
        for w in words:
            if len(w) > 3:
                seen[w] = seen.get(w, 0) + 1
        repeated_words = {k: v for k, v in seen.items() if v >= 3}
        
        if repeated_words:
            for word, count in sorted(repeated_words.items(), key=lambda x: -x[1])[:3]:
                memetics.append({
                    "meme": f"repeating '{word}'",
                    "count": count,
                    "analysis": f"You've used '{word}' {count} times",
                    "tip": "Vary your vocabulary - repetition can dilute meaning"
                })
        
        emoji_like = ['!!!', '???', '...', '...']
        for marker in emoji_like:
            if marker in all_text:
                memetics.append({
                    "meme": f"'{marker}'",
                    "count": all_text.count(marker),
                    "analysis": "Punctuation patterns can signal emotion",
                    "tip": "Let words do the work, not punctuation"
                })
        
        return memetics
    
    def _analyze_conversation_style(self) -> dict:
        if not self.utterances:
            return {}
        
        total_words = sum(len(u.text.split()) for u in self.utterances)
        avg_words = total_words / len(self.utterances)
        
        if avg_words < 5:
            style = "minimalist"
            desc = "Short, punchy responses"
        elif avg_words < 15:
            style = "conversational"
            desc = "Natural back-and-forth"
        elif avg_words < 30:
            style = "elaborate"
            desc = "Detailed and explanatory"
        else:
            style = "monologue"
            desc = "Long-form, information heavy"
        
        question_ratio = sum(1 for u in self.utterances if '?' in u.text) / len(self.utterances)
        
        if question_ratio > 0.4:
            listening = "inquisitive"
        elif question_ratio < 0.1:
            listening = "declarative"
        else:
            listening = "balanced"
        
        return {
            "style": style,
            "description": desc,
            "avg_length": round(avg_words, 1),
            "listening_type": listening,
            "tip": f"You're being {desc.lower()}. {'Maybe mix it up?' if style in ['minimalist', 'monologue'] else 'Sounds good!'}"
        }
    
    def _analyze_power_dynamics(self) -> dict:
        if len(self.utterances) < 2:
            return {}
        
        question_count = sum(1 for u in self.utterances if '?' in u.text)
        answer_indicators = ['because', 'actually', 'here\'s the thing', 'i think', 'i believe', 'i mean']
        answer_count = sum(1 for u in self.utterances if any(ind in u.text.lower() for ind in answer_indicators))
        
        if question_count > answer_count * 1.5:
            position = "accommodating"
            desc = "You're doing more asking than telling"
        elif answer_count > question_count * 1.5:
            position = "dominant"
            desc = "You're doing more telling than asking"
        else:
            position = "balanced"
            desc = "Pretty even give and take"
        
        emotional_variance = sum(abs(self.utterances[min(i+1, len(self.utterances)-1)].emotional_tone - u.emotional_tone) 
                                for i, u in enumerate(self.utterances[:-1])) / max(1, len(self.utterances)-1)
        
        return {
            "position": position,
            "description": desc,
            "question_answer_ratio": f"{question_count} Qs / {answer_count} As",
            "stability": "stable" if emotional_variance < 0.2 else "variable",
            "tip": "Good conversations balance asking and telling"
        }
    
    def _analyze_engagement(self) -> dict:
        if len(self.utterances) < 2:
            return {}
        
        topic_shifts = 0
        for i in range(1, len(self.utterances)):
            if self.utterances[i].subject != self.utterances[i-1].subject:
                topic_shifts += 1
        
        if topic_shifts == 0:
            engagement = "focused"
            desc = "Staying on topic"
        elif topic_shifts <= len(self.utterances) * 0.3:
            engagement = "flowing"
            desc = "Natural topic transitions"
        else:
            engagement = "scattered"
            desc = "Jumping around a lot"
        
        return {
            "engagement_type": engagement,
            "description": desc,
            "topic_shifts": topic_shifts,
            "tip": f"You're {desc.lower()}. {'Keep it up!' if engagement == 'focused' else 'Try to connect topics more' if engagement == 'scattered' else 'Nice flow!'}"
        }
    
    def _detect_projections(self) -> list:
        projections = []
        all_text = ' '.join(u.text.lower() for u in self.utterances)
        
        projection_patterns = [
            ("they're (angry|mad|upset)", "Projecting anger - you might be feeling it"),
            ("they('re| are| is) just doing this for attention", "Projection of attention-seeking"),
            ("they think they're (better|smarter)", "Possible self-worth projection"),
            ("everyone('s| is) out to get me", "Feeling targeted - might reflect internal state"),
            ("they('re| are| is) just jealous", "Projection of own jealousy"),
            ("nobody (likes|understands|cares)", "Rejection sensitivity"),
        ]
        
        for pattern, analysis in projection_patterns:
            if re.search(pattern, all_text):
                projections.append({
                    "pattern_type": "projection",
                    "detected": pattern.replace("(", "").replace(")", ""),
                    "analysis": analysis,
                    "source": "Freud: Defense Mechanisms"
                })
        
        return projections
    
    def _detect_agendas(self) -> list:
        agendas = []
        all_text = ' '.join(u.text.lower() for u in self.utterances)
        
        for agenda_type, info in AGENDA_DETECTION.items():
            matches = []
            for indicator in info["indicators"]:
                if indicator in all_text:
                    matches.append(indicator)
            if matches:
                agendas.append({
                    "agenda": info["agenda"],
                    "description": info["description"],
                    "indicators_found": matches,
                    "source": info["source"]
                })
        
        return agendas
    
    def _detect_subtexts(self) -> list:
        subtexts = []
        all_text = ' '.join(u.text.lower() for u in self.utterances)
        
        for subtext_type, info in SUBTEXTS_DETECTION.items():
            matches = []
            for indicator in info["indicators"]:
                if indicator in all_text:
                    matches.append(indicator)
            if matches:
                subtexts.append({
                    "type": subtext_type,
                    "hidden_meaning": info["hidden_meaning"],
                    "indicators_found": matches,
                    "source": info["source"]
                })
        
        return subtexts


class SimplifiedConversationGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Converso")
        self.root.geometry("800x650")
        self.root.configure(bg="#1e1e2e")
        
        self.analyzer = ConversationAnalyzer()
        self._setup_styles()
        self._create_widgets()
        
    def _setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        self.style.configure("Title.TLabel", background="#1e1e2e", foreground="#cdd6f4", font=("Segoe UI", 16, "bold"))
        self.style.configure("Subtitle.TLabel", background="#1e1e2e", foreground="#a6adc8", font=("Segoe UI", 10))
        self.style.configure("Card.TFrame", background="#313244")
        
    def _create_widgets(self):
        title = ttk.Label(self.root, text="👁  Converso  👁", style="Title.TLabel")
        title.pack(pady=(15, 5))
        
        subtitle = ttk.Label(self.root, text="Conversational Analysis & Insight", style="Subtitle.TLabel")
        subtitle.pack(pady=(0, 15))
        
        input_frame = ttk.Frame(self.root, style="Card.TFrame")
        input_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        ttk.Label(input_frame, text="Statement(s):", background="#313244", foreground="#cdd6f4").pack(anchor=tk.W, padx=15, pady=(15, 5))
        
        self.text_input = tk.Text(input_frame, height=5, bg="#45475a", fg="#cdd6f4", font=("Segoe UI", 11), insertbackground="#cdd6f4", wrap=tk.WORD)
        self.text_input.pack(fill=tk.X, padx=15, pady=(0, 10))
        self.text_input.bind('<Return>', self._handle_enter)
        
        mode_frame = ttk.Frame(input_frame, style="Card.TFrame")
        mode_frame.pack(fill=tk.X, padx=15, pady=(5, 0))
        
        self.stream_var = tk.BooleanVar(value=False)
        stream_check = tk.Checkbutton(mode_frame, text="Stream Mode (press Enter to add each line)", variable=self.stream_var, bg="#313244", fg="#cdd6f4", selectcolor="#45475a", command=self._toggle_stream_mode)
        stream_check.pack(side=tk.LEFT)
        
        enhance_btn = tk.Button(mode_frame, text="Auto-Enhance...", bg="#a6e3a1", fg="#1e1e2e", font=("Segoe UI", 9), command=self._show_enhancement_popup)
        enhance_btn.pack(side=tk.LEFT, padx=(15, 0))
        
        self.stream_label = ttk.Label(mode_frame, text="[Off]", background="#313244", foreground="#f38ba8", font=("Segoe UI", 9))
        self.stream_label.pack(side=tk.LEFT, padx=(10, 0))
        
        bottom_frame = ttk.Frame(input_frame, style="Card.TFrame")
        bottom_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        ttk.Label(bottom_frame, text="Emotional Tone:", background="#313244", foreground="#cdd6f4").pack(side=tk.LEFT, padx=(0, 10))
        
        self.emotion_var = tk.DoubleVar(value=0.5)
        emotion_slider = ttk.Scale(bottom_frame, from_=0.0, to=1.0, variable=self.emotion_var, orient=tk.HORIZONTAL, length=200)
        emotion_slider.pack(side=tk.LEFT, padx=(0, 5))
        
        self.emotion_label = ttk.Label(bottom_frame, text="Neutral", background="#313244", foreground="#89b4fa")
        self.emotion_label.pack(side=tk.LEFT, padx=(0, 20))
        
        self.emotion_var.trace_add('write', self._update_emotion_label)
        
        add_btn = tk.Button(bottom_frame, text="Add Statement(s)", bg="#89b4fa", fg="#1e1e2e", font=("Segoe UI", 10, "bold"), command=self.add_statement)
        add_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        reset_btn = tk.Button(bottom_frame, text="Reset", bg="#f38ba8", fg="#1e1e2e", font=("Segoe UI", 10), command=self.reset_all)
        reset_btn.pack(side=tk.RIGHT)
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.convo_frame = scrolledtext.ScrolledText(self.notebook, bg="#313244", fg="#cdd6f4", font=("Consolas", 10), insertbackground="#cdd6f4", wrap=tk.WORD)
        self.convo_frame.tag_config("num", foreground="#fab387", font=("Consolas", 10, "bold"))
        self.convo_frame.tag_config("text", foreground="#cdd6f4")
        self.convo_frame.tag_config("emotion", foreground="#89b4fa")
        self.notebook.add(self.convo_frame, text="Conversation")
        
        self.weak_frame = scrolledtext.ScrolledText(self.notebook, bg="#313244", fg="#cdd6f4", font=("Consolas", 10), insertbackground="#cdd6f4", wrap=tk.WORD)
        self.weak_frame.tag_config("title", foreground="#89b4fa", font=("Consolas", 11, "bold"))
        self.weak_frame.tag_config("issue", foreground="#f38ba8", font=("Consolas", 10, "bold"))
        self.weak_frame.tag_config("explain", foreground="#cdd6f4")
        self.weak_frame.tag_config("rhetoric", foreground="#a6e3a1")
        self.notebook.add(self.weak_frame, text="Weak Points")
        
        self.refine_frame = scrolledtext.ScrolledText(self.notebook, bg="#313244", fg="#cdd6f4", font=("Consolas", 10), insertbackground="#cdd6f4", wrap=tk.WORD)
        self.refine_frame.tag_config("title", foreground="#89b4fa", font=("Consolas", 11, "bold"))
        self.refine_frame.tag_config("tip", foreground="#a6e3a1", font=("Consolas", 10))
        self.refine_frame.tag_config("technique", foreground="#cba6f7", font=("Consolas", 10, "bold"))
        self.refine_frame.tag_config("source", foreground="#fab387", font=("Consolas", 9, "italic"))
        self.refine_frame.tag_config("casual", foreground="#94e2d5", font=("Consolas", 10))
        self.notebook.add(self.refine_frame, text="Refine Tips")
        
        self.summary_frame = scrolledtext.ScrolledText(self.notebook, bg="#313244", fg="#cdd6f4", font=("Consolas", 10), insertbackground="#cdd6f4", wrap=tk.WORD)
        self.summary_frame.tag_config("metric", foreground="#fab387")
        self.summary_frame.tag_config("value", foreground="#89b4fa", font=("Consolas", 10, "bold"))
        self.notebook.add(self.summary_frame, text="Summary")
        
        self.meta_frame = scrolledtext.ScrolledText(self.notebook, bg="#313244", fg="#cdd6f4", font=("Consolas", 10), insertbackground="#cdd6f4", wrap=tk.WORD)
        self.meta_frame.tag_config("title", foreground="#89b4fa", font=("Consolas", 11, "bold"))
        self.meta_frame.tag_config("pattern", foreground="#f38ba8", font=("Consolas", 10))
        self.meta_frame.tag_config("meme", foreground="#fab387", font=("Consolas", 10, "bold"))
        self.meta_frame.tag_config("analysis", foreground="#a6e3a1", font=("Consolas", 10))
        self.meta_frame.tag_config("tip", foreground="#cba6f7", font=("Consolas", 9, "italic"))
        self.notebook.add(self.meta_frame, text="Meta Analysis")
        
        self._create_enhancement_toolbar()
        
        self._display_empty()
    
    def _create_enhancement_toolbar(self):
        toolbar = ttk.Frame(self.root, style="Card.TFrame")
        toolbar.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        ttk.Label(toolbar, text="Quick Enhancements:", background="#313244", foreground="#cdd6f4", font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=(10, 10))
        
        quick_enhance = [
            ("Add Bridge", "add_bridge"),
            ("Add Evidence", "add_evidence"),
            ("Soften Claim", "soften_claim"),
            ("Acknowledge Opposition", "acknowledge_opposition"),
            ("Add Transition", "add_transition"),
            ("Add Conclusion", "add_conclusion"),
        ]
        
        for label, key in quick_enhance:
            btn = tk.Button(toolbar, text=label, bg="#45475a", fg="#cdd6f4", font=("Segoe UI", 8),
                           command=lambda k=key: self._quick_enhance(k))
            btn.pack(side=tk.LEFT, padx=2)
    
    def _quick_enhance(self, key):
        enh = AUTO_ENHANCEMENT_OPTIONS.get(key)
        if enh and enh['templates']:
            template = enh['templates'][0]
            self._insert_enhancement(template, None)
        
    def _update_emotion_label(self, *args):
        val = self.emotion_var.get()
        if val < 0.3:
            label = "Calm"
        elif val < 0.5:
            label = "Neutral"
        elif val < 0.7:
            label = "Engaged"
        else:
            label = "Intense"
        self.emotion_label.config(text=label)
        
    def _display_empty(self):
        empty = "\n\nNo statements added yet.\n\nType a statement above and click 'Add Statement' to begin."
        self.convo_frame.delete(1.0, tk.END)
        self.convo_frame.insert(tk.END, empty)
        
        self.weak_frame.delete(1.0, tk.END)
        self.weak_frame.insert(tk.END, "\n\nNo analysis yet.\n\nWeak points will appear here as you add statements.")
        
        self.refine_frame.delete(1.0, tk.END)
        self.refine_frame.insert(tk.END, "\n\nNo tips yet.\n\nTips will appear here as you build your narrative.")
        
        self.summary_frame.delete(1.0, tk.END)
        self.summary_frame.insert(tk.END, "\n\nNo data available.\n\nAdd statements to see metrics.")
        
        self.meta_frame.delete(1.0, tk.END)
        self.meta_frame.insert(tk.END, "\n\nNo meta analysis yet.\n\nAdd statements to see conversation patterns.")
        
    def add_statement(self):
        text = self.text_input.get("1.0", tk.END).strip()
        
        if not text:
            messagebox.showwarning("Empty Input", "Please enter a statement.")
            return
        
        emotion = self.emotion_var.get()
        
        if self.stream_var.get():
            lines = [l.strip() for l in text.split('\n') if l.strip()]
            for line in lines:
                self.analyzer.add_utterance(line, emotion)
        else:
            self.analyzer.add_utterance(text, emotion)
        
        self.text_input.delete("1.0", tk.END)
        self.text_input.focus()
        
        self._update_display()
        
    def _handle_enter(self, event):
        if self.stream_var.get():
            text = self.text_input.get("1.0", tk.END).strip()
            if text:
                line = text.split('\n')[-1].strip()
                if line:
                    self.analyzer.add_utterance(line, self.emotion_var.get())
                    self.text_input.delete("1.0", tk.END)
                    self._update_display()
            return "break"
        return None
        
    def _toggle_stream_mode(self):
        if self.stream_var.get():
            self.stream_label.config(text="[Press Enter after each line]", foreground="#a6e3a1")
            self.text_input.config(height=3)
        else:
            self.stream_label.config(text="[Off]", foreground="#f38ba8")
            self.text_input.config(height=5)
        
    def reset_all(self):
        self.analyzer.clear()
        self._display_empty()
    
    def _show_enhancement_popup(self):
        popup = tk.Toplevel(self.root)
        popup.title("Auto-Enhancement Options")
        popup.geometry("600x500")
        popup.configure(bg="#1e1e2e")
        
        ttk.Label(popup, text="Select an enhancement type:", background="#1e1e2e", foreground="#cdd6f4", font=("Segoe UI", 12, "bold")).pack(pady=(15, 10))
        
        scroll_canvas = tk.Canvas(popup, bg="#1e1e2e", highlightthickness=0)
        scroll_frame = ttk.Frame(scroll_canvas, style="Card.TFrame")
        scrollbar = ttk.Scrollbar(popup, orient="vertical", command=scroll_canvas.yview)
        scroll_canvas.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        canvas_window = scroll_canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        
        def on_frame_configure(event):
            scroll_canvas.configure(scrollregion=scroll_canvas.bbox("all"))
        scroll_frame.bind("<Configure>", on_frame_configure)
        
        for key, enh in AUTO_ENHANCEMENT_OPTIONS.items():
            btn_frame = ttk.Frame(scroll_frame, style="Card.TFrame")
            btn_frame.pack(fill=tk.X, padx=10, pady=5)
            
            btn = tk.Button(btn_frame, text=enh['name'], bg="#45475a", fg="#cdd6f4", font=("Segoe UI", 10, "bold"), 
                           command=lambda k=key: self._apply_enhancement(k, popup))
            btn.pack(side=tk.LEFT, padx=(0, 10))
            
            desc = ttk.Label(btn_frame, text=enh['description'], background="#313244", foreground="#a6adc8", font=("Segoe UI", 9))
            desc.pack(side=tk.LEFT)
        
        ttk.Label(popup, text="Click a button to see templates and apply to your text", background="#1e1e2e", foreground="#6c7086", font=("Segoe UI", 9)).pack(pady=(10, 15))
    
    def _apply_enhancement(self, key, popup):
        popup.destroy()
        
        enh = AUTO_ENHANCEMENT_OPTIONS.get(key)
        if not enh:
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Apply: {enh['name']}")
        dialog.geometry("550x400")
        dialog.configure(bg="#1e1e2e")
        
        ttk.Label(dialog, text=f"{enh['name']} - Select a template:", background="#1e1e2e", foreground="#cdd6f4", font=("Segoe UI", 11, "bold")).pack(pady=(15, 10))
        
        templates_frame = ttk.Frame(dialog, style="Card.TFrame")
        templates_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        for template in enh['templates']:
            t_btn = tk.Button(templates_frame, text=f'"{template}"', bg="#45475a", fg="#cdd6f4", font=("Segoe UI", 9), 
                            anchor="w", justify=tk.LEFT, wraplength=500,
                            command=lambda t=template: self._insert_enhancement(t, dialog))
            t_btn.pack(fill=tk.X, pady=3)
        
        ttk.Label(dialog, text="Template will be inserted at cursor in input area", background="#1e1e2e", foreground="#6c7086", font=("Segoe UI", 9)).pack(pady=(10, 15))
    
    def _insert_enhancement(self, template, dialog):
        dialog.destroy()
        current = self.text_input.get("1.0", tk.END).strip()
        if current:
            self.text_input.insert(tk.END, " " + template)
        else:
            self.text_input.insert("1.0", template)
        self.text_input.focus()
        self.text_input.see(tk.END)
        
    def _generate_refinement_tips(self):
        self.refine_frame.delete(1.0, tk.END)
        
        if not self.analyzer.utterances:
            self.refine_frame.insert(tk.END, "\n\nNo tips yet.\nAdd statements to see refinement suggestions.")
            return
        
        tips_generated = []
        weak_types = [wp['issue_type'] for wp in self.analyzer.weak_points]
        subjects = [u.subject for u in self.analyzer.utterances]
        
        subject_category = None
        for s in subjects:
            if s in SUBJECT_EMOTIONAL_CONTEXT:
                subject_category = s
                break
        
        if subject_category:
            subject_info = SUBJECT_EMOTIONAL_CONTEXT[subject_category]
            tips_generated.append({
                "type": "subject",
                "title": f"Subject-Specific: {subject_category.title()} Discourse",
                "content": subject_info['description'],
                "dos": subject_info.get('emotional_dos', []),
                "donts": subject_info.get('emotional_donts', []),
                "approaches": subject_info.get('effective_approaches', []),
                "sources": subject_info.get('sources', [])
            })
        
        if len(self.analyzer.utterances) == 1:
            tips_generated.append({
                "type": "opening",
                "title": "Open Strong (Aristotle's Exordium)",
                "content": "Your opening establishes everything. Aristotle's 'Exordium' teaches: capture attention, show relevance, preview your case."
            })
        
        if len(self.analyzer.utterances) >= 2:
            tips_generated.append({
                "type": "structure",
                "title": "Build with Progression (Cicero's Method)",
                "content": "Use Cicero's 5 canons: Invention, Arrangement, Style, Memory, Delivery. Focus: State thesis -> Support -> Conclude."
            })
        
        if len(self.analyzer.utterances) >= 3:
            tips_generated.append({
                "type": "persuasion",
                "title": "Balance All Three Appeals (Aristotle)",
                "content": "Great rhetoric needs: ETHOS (credibility), PATHOS (emotion), LOGOS (logic). Include credibility markers, emotional resonance, and logical support."
            })
        
        for wp_type in set(weak_types):
            if wp_type in RHETORIC_TIPS_BY_WEAKNESS:
                tips_generated.append({
                    "type": "fix",
                    "title": f"Fix: {wp_type.replace('_', ' ').title()}",
                    "content": "Specific fixes:",
                    "fixes": RHETORIC_TIPS_BY_WEAKNESS[wp_type]
                })
        
        if len(set(subjects)) > 1 and 'digression' in weak_types:
            tips_generated.append({
                "type": "coherence",
                "title": "Bridge Your Topics (Coherence)",
                "content": "Use bridging phrases: 'This connects to our earlier point about...' or 'Building on what we discussed regarding...'"
            })
        
        emotions = [u.emotional_tone for u in self.analyzer.utterances]
        if max(emotions) - min(emotions) > 0.5:
            tips_generated.append({
                "type": "tone",
                "title": "Smooth Emotional Arc (Pathos Control)",
                "content": "Manage tone shifts: 'While this is concerning, let's approach it calmly.' 'On the other hand...'"
            })
        
        tips_generated.append({
            "type": "general",
            "title": "Classical Rhetoric Framework (Perelman)",
            "content": "Start from common ground. Use 'presence' - make key ideas memorable. Build 'unanimity' - find shared values."
        })
        
        tips_generated.append({
            "type": "enhance",
            "title": "Auto-Enhancement Options",
            "content": "Add these elements to strengthen your narrative:",
            "enhancements": list(AUTO_ENHANCEMENT_OPTIONS.keys())
        })
        
        if len(self.analyzer.utterances) >= 3:
            tips_generated.append({
                "type": "delivery",
                "title": "Consider Delivery (Quintilian)",
                "content": "'A good person speaking well.' Appropriate pace, vocal variety, strategic pauses, body language alignment."
            })
        
        tips_generated.append({
            "type": "conclusion",
            "title": "Plan Your Close (Peroration)",
            "content": "Aristotle's Peroration: Summarize key points, amplify strongest argument, call to action. 'In conclusion...'"
        })
        
        tips_generated.append({
            "type": "casual",
            "title": "Casual Chat Tips",
            "content": "Keep it natural:",
            "casual_tips": [
                "Use 'yeah' and 'nah' sparingly - too many sound uncertain",
                "Match the other person's energy - if they're casual, loosen up",
                "Don't over-explain. A quick 'basically...' or 'I mean...' works wonders",
                "Stories hit different in conversation - keep them short and punchy",
                "Ask follow-ups: 'wait, what happened next?' keeps things flowing"
            ]
        })
        
        tips_generated.append({
            "type": "casual_fix",
            "title": "Quick Fixes for Casual Chat",
            "content": "If things feel stiff, try:",
            "casual_fixes": [
                "Swap 'Furthermore' for 'also' or 'oh and'",
                "Replace 'In conclusion' with 'So basically' or 'long story short'",
                "Instead of 'I would argue that' try 'I think' or 'feel like'",
                "Use 'honestly' sparingly - it can sound defensive",
                "Add 'you know?' or 'right?' sparingly to check in"
            ]
        })
        
        tips_generated.append({
            "type": "dbt",
            "title": "DBT: Stay Grounded",
            "content": "Dialectical Behavior Therapy skills:",
            "dbt_tips": [
                "Mindfulness: Notice before you react - just observe the feeling",
                "Distress tolerance: You can survive this feeling without acting on it",
                "Emotion regulation: Check if the feeling fits the facts",
                "Interpersonal: Use DEAR MAN - Describe, Express, Assert, Reinforce"
            ]
        })
        
        tips_generated.append({
            "type": "dbt_casual",
            "title": "DBT for Everyday",
            "content": "Quick DBT-style reframes:",
            "dbt_casual": [
                "Instead of 'I'm so stupid' - try 'I made a mistake, that's human'",
                "Instead of 'they're awful' - try 'we disagree on this'",
                "Instead of 'I can't handle this' - try 'this is hard but I can get through it'",
                "Instead of 'they're wrong to feel that' - try 'their feelings make sense to them'",
                "Instead of 'everything is ruined' - try 'this is hard right now'"
            ]
        })
        
        for i, tip in enumerate(tips_generated[:12], 1):
            self.refine_frame.insert(tk.END, f"\n{'='*50}\n", "title")
            self.refine_frame.insert(tk.END, f"{i}. {tip['title']}\n\n", "title")
            
            if tip.get('dos'):
                self.refine_frame.insert(tk.END, "   DO:\n", "technique")
                for d in tip['dos'][:3]:
                    self.refine_frame.insert(tk.END, f"     + {d}\n", "tip")
                self.refine_frame.insert(tk.END, "\n   DON'T:\n", "technique")
                for d in tip.get('donts', [])[:3]:
                    self.refine_frame.insert(tk.END, f"     - {d}\n", "tip")
                if tip.get('approaches'):
                    self.refine_frame.insert(tk.END, "\n   EFFECTIVE APPROACHES:\n", "technique")
                    for a in tip['approaches'][:3]:
                        self.refine_frame.insert(tk.END, f"     * {a}\n", "tip")
                if tip.get('sources'):
                    self.refine_frame.insert(tk.END, "\n   SOURCES:\n", "source")
                    for s in tip['sources'][:2]:
                        self.refine_frame.insert(tk.END, f"     {s}\n", "source")
            elif tip.get('fixes'):
                for fix in tip['fixes'][:3]:
                    self.refine_frame.insert(tk.END, f"     - {fix}\n", "tip")
            elif tip.get('enhancements'):
                for enh_key in tip['enhancements'][:5]:
                    enh = AUTO_ENHANCEMENT_OPTIONS[enh_key]
                    self.refine_frame.insert(tk.END, f"\n   [{enh['name']}]\n", "technique")
                    self.refine_frame.insert(tk.END, f"   {enh['description']}\n", "tip")
                    for t in enh['templates'][:2]:
                        self.refine_frame.insert(tk.END, f"     \"{t}\"\n", "tip")
            elif tip.get('casual_tips'):
                for ct in tip['casual_tips'][:5]:
                    self.refine_frame.insert(tk.END, f"     ~ {ct}\n", "tip")
            elif tip.get('casual_fixes'):
                for cf in tip['casual_fixes'][:5]:
                    self.refine_frame.insert(tk.END, f"     * {cf}\n", "tip")
            elif tip.get('dbt_tips'):
                for dt in tip['dbt_tips']:
                    self.refine_frame.insert(tk.END, f"     • {dt}\n", "tip")
            elif tip.get('dbt_casual'):
                self.refine_frame.insert(tk.END, "   Reframe:\n", "technique")
                for dc in tip['dbt_casual']:
                    self.refine_frame.insert(tk.END, f"     - {dc}\n", "tip")
            else:
                self.refine_frame.insert(tk.END, f"{tip['content']}\n", "tip")
            
            if tip['type'] in ['structure', 'persuasion', 'conclusion']:
                self.refine_frame.insert(tk.END, "\n   Source: Classical Rhetoric (Aristotle, Cicero)\n", "source")
            elif tip['type'] == 'delivery':
                self.refine_frame.insert(tk.END, "\n   Source: Quintilian, Institutio Oratoria\n", "source")
            elif tip['type'] == 'general':
                self.refine_frame.insert(tk.END, "\n   Source: The New Rhetoric (Perelman)\n", "source")
            elif tip['type'] == 'subject':
                self.refine_frame.insert(tk.END, "\n   Source: Subject-Specific Rhetoric\n", "source")
            elif tip['type'] in ['casual', 'casual_fix']:
                self.refine_frame.insert(tk.END, "\n   Just chat vibes ✨\n", "source")
            elif tip['type'] in ['dbt', 'dbt_casual']:
                self.refine_frame.insert(tk.END, "\n   Source: DBT (Marsha Linehan)\n", "source")
    
    def _generate_meta_analysis(self):
        self.meta_frame.delete(1.0, tk.END)
        
        if not self.analyzer.utterances:
            self.meta_frame.insert(tk.END, "\n\nNo meta analysis yet.\nAdd statements to see how your conversation patterns look.")
            return
        
        meta = self.analyzer.get_meta_analysis()
        
        self.meta_frame.insert(tk.END, "\n=== CONVERSATIONAL PATTERNS ===\n\n", "title")
        
        patterns = meta.get('patterns', [])
        if not patterns:
            self.meta_frame.insert(tk.END, "No specific patterns detected. Your conversation looks pretty natural!\n\n", "analysis")
        else:
            for p in patterns[:5]:
                self.meta_frame.insert(tk.END, f"[{p['type'].replace('_', ' ').title()}]\n", "pattern")
                self.meta_frame.insert(tk.END, f"  {p.get('description', '')}\n", "analysis")
                if p.get('casual_tip'):
                    self.meta_frame.insert(tk.END, f"  💡 {p['casual_tip']}\n\n", "tip")
        
        self.meta_frame.insert(tk.END, "\n=== MEMETIC ANALYSIS ===\n\n", "title")
        
        memetics = meta.get('memetics', [])
        if not memetics:
            self.meta_frame.insert(tk.END, "No repetitive verbal tics detected!\n\n", "analysis")
        else:
            for m in memetics[:6]:
                self.meta_frame.insert(tk.END, f"'{m['meme']}' (x{m['count']})\n", "meme")
                self.meta_frame.insert(tk.END, f"  {m['analysis']}\n", "analysis")
                if m.get('tip'):
                    self.meta_frame.insert(tk.END, f"  💡 {m['tip']}\n\n", "tip")
        
        self.meta_frame.insert(tk.END, "\n=== CONVERSATION STYLE ===\n\n", "title")
        
        style = meta.get('conversation_style', {})
        if style:
            self.meta_frame.insert(tk.END, f"Style: ", "pattern")
            self.meta_frame.insert(tk.END, f"{style.get('style', 'n/a').title()}\n", "analysis")
            self.meta_frame.insert(tk.END, f"  {style.get('description', '')}\n", "analysis")
            self.meta_frame.insert(tk.END, f"Avg length: {style.get('avg_length', 0)} words\n", "analysis")
            self.meta_frame.insert(tk.END, f"Approach: {style.get('listening_type', 'n/a')}\n", "analysis")
            if style.get('tip'):
                self.meta_frame.insert(tk.END, f"\n💡 {style['tip']}\n\n", "tip")
        
        self.meta_frame.insert(tk.END, "\n=== POWER DYNAMICS ===\n\n", "title")
        
        power = meta.get('power_dynamics', {})
        if power:
            self.meta_frame.insert(tk.END, f"Position: ", "pattern")
            self.meta_frame.insert(tk.END, f"{power.get('position', 'n/a').title()}\n", "analysis")
            self.meta_frame.insert(tk.END, f"  {power.get('description', '')}\n", "analysis")
            self.meta_frame.insert(tk.END, f"Q&A: {power.get('question_answer_ratio', 'n/a')}\n", "analysis")
            self.meta_frame.insert(tk.END, f"Emotional: {power.get('stability', 'n/a')}\n", "analysis")
            if power.get('tip'):
                self.meta_frame.insert(tk.END, f"\n💡 {power['tip']}\n\n", "tip")
        
        self.meta_frame.insert(tk.END, "\n=== ENGAGEMENT ===\n\n", "title")
        
        engagement = meta.get('engagement_indicators', {})
        if engagement:
            self.meta_frame.insert(tk.END, f"Type: ", "pattern")
            self.meta_frame.insert(tk.END, f"{engagement.get('engagement_type', 'n/a').title()}\n", "analysis")
            self.meta_frame.insert(tk.END, f"  {engagement.get('description', '')}\n", "analysis")
            self.meta_frame.insert(tk.END, f"Topic shifts: {engagement.get('topic_shifts', 0)}\n", "analysis")
            if engagement.get('tip'):
                self.meta_frame.insert(tk.END, f"\n💡 {engagement['tip']}\n", "tip")
        
        projections = meta.get('projections', [])
        if projections:
            self.meta_frame.insert(tk.END, "\n=== SUBCONSCIOUS PROJECTIONS ===\n\n", "title")
            for p in projections:
                self.meta_frame.insert(tk.END, f"[Projecting: {p['detected']}]\n", "pattern")
                self.meta_frame.insert(tk.END, f"  {p['analysis']}\n", "analysis")
                self.meta_frame.insert(tk.END, f"  Source: {p.get('source', 'Psychology')}\n\n", "tip")
        
        agendas = meta.get('agendas', [])
        if agendas:
            self.meta_frame.insert(tk.END, "\n=== POTENTIAL AGENDAS ===\n\n", "title")
            for a in agendas:
                self.meta_frame.insert(tk.END, f"[{a['agenda']}]\n", "pattern")
                self.meta_frame.insert(tk.END, f"  {a['description']}\n", "analysis")
                self.meta_frame.insert(tk.END, f"  Found: {', '.join(a['indicators_found'])}\n", "tip")
                self.meta_frame.insert(tk.END, f"  Source: {a.get('source', 'Psychology')}\n\n", "tip")
        
        subtexts = meta.get('subtexts', [])
        if subtexts:
            self.meta_frame.insert(tk.END, "\n=== HIDDEN SUBTEXTS ===\n\n", "title")
            for s in subtexts:
                self.meta_frame.insert(tk.END, f"[{s['type'].replace('_', ' ').title()}]\n", "pattern")
                self.meta_frame.insert(tk.END, f"  {s['hidden_meaning']}\n", "analysis")
                self.meta_frame.insert(tk.END, f"  Clues: {', '.join(s['indicators_found'])}\n", "tip")
                self.meta_frame.insert(tk.END, f"  Source: {s.get('source', '')}\n\n", "tip")
        
        if not projections and not agendas and not subtexts:
            self.meta_frame.insert(tk.END, "\n=== PSYCHOLOGICAL ANALYSIS ===\n\n", "title")
            self.meta_frame.insert(tk.END, "No strong psychological patterns detected.\n", "analysis")
            self.meta_frame.insert(tk.END, "Sources: Freud, Carl Rogers, Brené Brown, Gottman, Karpman\n", "tip")
    
    def _update_display(self):
        self.convo_frame.delete(1.0, tk.END)
        
        if not self.analyzer.utterances:
            self.convo_frame.insert(tk.END, "\nNo statements yet.")
            return
            
        for i, utt in enumerate(self.analyzer.utterances):
            emotion_indicator = ["[C]", "[N]", "[E]", "[I]"][int(utt.emotional_tone * 3)]
            self.convo_frame.insert(tk.END, f"{i + 1}. ", "num")
            self.convo_frame.insert(tk.END, f"{utt.text}\n", "text")
            subject_display = utt.subject.title() if utt.subject else "general"
            self.convo_frame.insert(tk.END, f"    Subject: {subject_display}  |  {emotion_indicator}\n", "emotion")
            if utt.keywords:
                self.convo_frame.insert(tk.END, f"    Keywords: {', '.join(utt.keywords[:4])}\n", "emotion")
            if utt.loaded_terms:
                self.convo_frame.insert(tk.END, f"    Loaded: {', '.join(utt.loaded_terms)}\n", "issue")
            self.convo_frame.insert(tk.END, "\n")
        
        self.weak_frame.delete(1.0, tk.END)
        
        if not self.analyzer.weak_points:
            self.weak_frame.insert(tk.END, "\n\nNo weak points detected!\n\nYour narrative flow appears cohesive.", "title")
        else:
            self.weak_frame.insert(tk.END, f"Weak Points Found: {len(self.analyzer.weak_points)}\n\n", "title")
            
            for wp in self.analyzer.weak_points:
                self.weak_frame.insert(tk.END, f"[{wp['position'] + 1}] ", "issue")
                self.weak_frame.insert(tk.END, f"{wp['issue_type'].replace('_', ' ').title()}\n", "issue")
                self.weak_frame.insert(tk.END, f"    \"{wp['text']}\"\n\n", "explain")
                self.weak_frame.insert(tk.END, f"    Why: {wp['explanation']}\n\n", "explain")
                if wp['rhetoric']:
                    self.weak_frame.insert(tk.END, f"    Fix:\n", "rhetoric")
                    for tip in wp['rhetoric']:
                        self.weak_frame.insert(tk.END, f"      - {tip}\n", "rhetoric")
                self.weak_frame.insert(tk.END, "\n" + "-" * 50 + "\n\n")
        
        self._generate_refinement_tips()
        
        self._generate_meta_analysis()
        
        summary = self.analyzer.get_summary()
        self.summary_frame.delete(1.0, tk.END)
        self.summary_frame.insert(tk.END, "=== Narrative Analysis ===\n\n", "title")
        self.summary_frame.insert(tk.END, f"Statements: ", "metric")
        self.summary_frame.insert(tk.END, f"{summary['total_utterances']}\n", "value")
        self.summary_frame.insert(tk.END, f"Transitions: ", "metric")
        self.summary_frame.insert(tk.END, f"{summary['transitions_analyzed']}\n", "value")
        self.summary_frame.insert(tk.END, f"Coherence: ", "metric")
        self.summary_frame.insert(tk.END, f"{summary['average_coherence']} ({summary['coherence_level']})\n", "value")
        self.summary_frame.insert(tk.END, f"Weak Points: ", "metric")
        self.summary_frame.insert(tk.END, f"{summary['weak_points_found']}\n", "value")
        self.summary_frame.insert(tk.END, f"Avg Emotion: ", "metric")
        self.summary_frame.insert(tk.END, f"{summary['average_emotion']}\n", "value")


def main():
    root = tk.Tk()
    app = SimplifiedConversationGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
