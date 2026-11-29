# LangGraph workflow

```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
	__start__([<p>__start__</p>]):::first
	do_measure(do_measure)
	do_vision(do_vision)
	do_search(do_search)
	do_analyze(do_analyze)
	agent_coding(agent_coding)
	agent_website_ops(agent_website_ops)
	agent_business(agent_business)
	agent_study(agent_study)
	agent_personal(agent_personal)
	agent_general(agent_general)
	do_rca(do_rca)
	do_solutions(do_solutions)
	do_decision(do_decision)
	__end__([<p>__end__</p>]):::last
	__start__ -.-> do_measure;
	__start__ -.-> do_search;
	__start__ -.-> do_vision;
	agent_business --> do_rca;
	agent_coding --> do_rca;
	agent_general --> do_rca;
	agent_personal --> do_rca;
	agent_study --> do_rca;
	agent_website_ops --> do_rca;
	do_analyze -.-> agent_business;
	do_analyze -.-> agent_coding;
	do_analyze -.-> agent_general;
	do_analyze -.-> agent_personal;
	do_analyze -.-> agent_study;
	do_analyze -.-> agent_website_ops;
	do_measure -.-> do_search;
	do_measure -.-> do_vision;
	do_rca --> do_solutions;
	do_search --> do_analyze;
	do_solutions --> do_decision;
	do_vision --> do_search;
	do_decision --> __end__;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc

```
