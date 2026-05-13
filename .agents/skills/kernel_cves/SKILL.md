---
name: kernel-cves
description: Provide information about CVEs fixed on Ubuntu kernels
license: GPL
compatibility: opencode
metadata:
  audience: Canonical kernel developers
---

# Skill: CVEs fixed on Ubuntu kernels

## Context:
On Ubuntu kernels, CVE fixes will have one or more CVE numbers mentioned on
the git commit message, in the format 'CVE-YYYY-XXXX', where 'YYYY' is the
year of the CVE and 'XXXX' is a number that contains at least one digit.
Valid CVE mentions is when a commit message line contains only the CVE
and nothing more. 
It's not necessary to read the git change itself, the git commit message
is enough.

## What I do
- I use the local git-mcp-server MCP server to get information from the Ubuntu
  kernels git repos
- I will be working based on Ubuntu series (e.g. Resolute, Noble, etc)
- When requested to look into commits from a Ubuntu series, I will first use the
  kernel-series skill to check if the series is supported.
- To process the request, I will provide a series and a time range to the
  MCP server
- I will ask the MCP server to checkout the 'master-next' branch, fetch the
  up-to-date branch from the origin and reset the local branch to the remote
  branch tip.
- I will then instruct the MCP server to read the commit messages of the commits
  applied to that branch for the past X months.
- Given the list of commits, I will look at the commit messages to find
  references to CVEs.
- Given the commits who have reference to CVEs, I will build a list of which
  CVEs were fixed, and the number of commits mentioning those CVEs.

## What not to do
- Do not manually fetch any kernel tree, use only the the local git-mcp-server
MCP server for it.
