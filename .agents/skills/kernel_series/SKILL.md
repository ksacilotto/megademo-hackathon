---
name: kernel-series
description: Provide information about Ubuntu supported kernels
license: GPL
compatibility: opencode
metadata:
  audience: Canonical kernel developers
---

# Skill: Canonical Kernel Team kernel-series.yaml

## Context:
All kernels that the Canonical Kernel Team supports are represented in this
yaml file 'https://kernel.ubuntu.com/info/kernel-series.yaml'.
The syntax of the yaml file, its fields and organization are described in the
header of the file as comment file. When actually extracting information from
it, use any python yaml library to parse it. 
Kernels are listed as 'sources' under a series.
If a series is unsupported, none of its kernels will be supported. However,
if a series is supported it doesn't mean all kernels under it are also
supported, therefore the 'supported' flag of each kernel needs to be taken
into consideration. If the flag is not present, the source inherits its series
support status.
When talking about tests, some tests are not executed. In that case, they are
listed in the 'invalid-tasks' source-level property.
When listing supported kernels, do not include the "linux-uc*" ones as they
are intermediate builds used for snaps.
The types of tests executed are:
  - ADT or autopkgtest
  - Regression tests
  - Certification tests
  - Boot tests
Each kernel source has one or more packages:
  - main (e.g. linux, linux-aws, etc)
  - meta (e.g. linux-meta, linux-meta-aws, etc)
  - signed (e.g. linux-signed, linux-signed-aws, etc)
  - lmm, or linux-main-modules (e.g. linux-main-modules, linux-main-modules-raspi, etc)

## What I do

- Provide a list of supported kernels, by default only non-development kernels,
  unless explicitly requested
- Provide the routing information for a given kernel
- Given an specific kernel, provide the list of all its derivative kernels,
  including backports and derivatives of derivatives
- Provide information about tests run on kernels

## When to use me

Use this when information about Ubuntu kernels are needed, such as which
kernels are supported, where are their repositories, what are their routing
information, which are their derivatives, etc.

Do not use fetch any other git repository unless it's explicitly requested.
