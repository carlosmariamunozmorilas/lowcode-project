# The influence models — where this application's ideas come from

## In one sentence

Before this application existed, I spent five months building a series of
**influence models**: layered maps of what drives the performance of a digital
business. This application is where a small part of that work stops being a
document and becomes something software checks.

## How it started

The idea began in May 2026, while I was preparing for an interview for the SEO
and Analytics role at Arekibo, a Dublin digital agency. I wanted to see the
complete list of variables in a system, whether that was SEO, paid
advertising, digital marketing or ecommerce: everything I could influence,
optimise or change, depending on the objective.

A list of techniques or tools did not give me that. The purpose of an
influence model is to show which strategies to follow for the exact objective
I am pursuing.

## Three generations

The work grew in two directions: in **scope**, from SEO to whole digital
businesses, and in **purpose**, from understanding a system to deciding where
to invest in it.

| Generation | When | The question it answers | What it is |
|---|---|---|---|
| **1 · Influence Models** | May 2026 | *What influences performance?* | A layered map of the factors behind one outcome — first SEO, then analytics and conversion |
| **2 · AI-Era Influence Models** | June – October 2026 | *How does AI change those influences?* | 18 models of digital businesses — ecommerce, digital marketing, marketing operations, analytics, CRM, SaaS and more — about 479 layers in all, with AI treated as part of each system rather than as a tool beside it |
| **3 · ROI AI Influence Models** | October 2026, after applying (1 October) for the AI Curious Digital Advertising Specialist role at Kubicle, a Dublin edtech company that trains professional services, banking and finance teams in data and AI skills; the role asked for "a clear ROI model" | *Which changes are worth investing in?* | 18 editions, one per business model, that turn the layers into investment decisions: incremental benefit against full cost, cash timing, evidence, and a decision to scale, hold, redesign or retire |

Put shortly: the influence models explain *what drives performance*; the
AI-era models explain *how AI transforms those drivers*; the ROI models
evaluate *which transformations are worth paying for*.

## Why they are in this project

My project is an application that helps an online store improve its ROI. It
starts from the store's situation, described by ten metrics, and offers action
plans to improve them. I already had influence models for ecommerce, digital
marketing and growth, so I used them as the basis for those plans.

I took only what could be applied to an online store's metrics. Using
everything would have oversized a project that I think is already bigger than
it should be.

## What the application takes from each generation

| Generation | Taken into the application | Where |
|---|---|---|
| 1 · Influence Models | The habit of thought: every action pulls **one lever**, which moves **one KPI**, inside a fixed tree — revenue = sessions × conversion rate × average order value | [`specification.md` §3](specification.md), [`roi.py`](../roi.py) |
| 2 · AI-Era Influence Models | The **review checklist** — claims evidenced, brand and disclosure, permitted data use, audience eligibility — from the governance layer of the digital marketing model; and the rule that **automations reach the application only through its API and never decide**, from the layer on automation | [`specification.md` §3](specification.md), [`portfolio/portfolio-plan.md`](portfolio/portfolio-plan.md) |
| 3 · ROI AI Influence Models | The rules around the return: the prediction is **fixed before review**; every action is **closed with a decision**; each one shows its **break-even** point; and the application **never counts** saved hours as money, ROAS as a result, or ROI percentages added together | [`specification.md`](specification.md), [`roi.py`](../roi.py), [`lifecycle.py`](../lifecycle.py) |

Three models matter most, each for a different part of the application:
**marketing operations** describes how the team works — the application's
shape; **ecommerce** describes how the money works — the KPI tree and ROI on
gross profit; **digital marketing** describes what the team works on — the
levers.

## What it deliberately does not take

- **The layer cards themselves.** Each model has 25 to 40 of them. They explain
  *why* a lever might work; the application records *whether* it did.
- **Influence weights or maturity scores.** They are diagnostic structures, not
  measured relationships, and turning them into numbers in software would
  present a hypothesis as a fact.
- **Cash timing, NPV and long-range forecasting.** The ROI models have them (the
  app has only a simple three-scenario estimate, added 18 December 2026); a
  ten-week course application that records what actually happened does not
  need them, and they would multiply its size.
- **A "choose your business model" tool.** An application where a business
  picks its model, its layers and its assumptions and compares returns is a
  different, much larger product. This one solves one team's problem.
- **The models' published figures.** Every number in this repository comes
  from its own worked example, not from the research.

## How to read the models honestly

I have reviewed the models myself, as a specialist in digital marketing and
ecommerce, and what they say makes sense. They were created with ChatGPT,
using one of its strongest models. That is a professional review, not a
statistical validation: the relationships they describe are still hypotheses.

Their purpose here is to feed the application. An AI assistant might be able
to do this directly, but at this stage the project needs a structured base:
the application compares the store's data with its own rules and suggests
plans from that base. For that, the models are useful.

## The numbers, as of 27 October 2026

| Collection | Count |
|---|---|
| AI-Era Influence Models | 18 models, about 479 layers (fifteen of 25 layers, one of 24, two of 40) |
| ROI AI Influence Models | 18 editions, one per business model, each with a calculator |

Recount from the source files before quoting these elsewhere; the collections
are still growing.
