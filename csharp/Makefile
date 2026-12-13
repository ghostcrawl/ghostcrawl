# csharp lane one-command parity runner.
#
# `make parity-e2e` runs the xUnit sweep in tests/ParityE2ETests.cs, which exercises
# EVERY user-surface row in scripts/phase178/rowset.json ONCE against the REAL cloud
# test tenant and writes one transcript per row to 178-EVIDENCE/csharp/ (per
# scripts/phase178/TRANSCRIPT-SCHEMA.md).
#
# Secrets: the token is read from GHOSTCRAWL_API_KEY (NEVER hardcoded); if it is
# unset the test SKIPS and fabricates nothing. The real-backend sweep is wrapped in the
# shared flock run-lock (scripts/phase178/parity-run.sh) so concurrent-wave lanes
# serialize their hits to the single shared tenant (W2). NOTE: this is a live-network
# integration run and is EXPECTED to exceed the 30s soft-latency guidance — network-bound,
# not a hang (W5).
#
#   export GHOSTCRAWL_API_KEY='<locked-down test-tenant token>'   # revoked after run
#   export GHOSTCRAWL_BASE_URL='<cloud test tenant base URL>'     # optional
#   make -C sdks/csharp parity-e2e            # all rows
#   make -C sdks/csharp parity-e2e ROW=pdf    # one row
#
# The C# 8.x SDK is installed portably under $HOME/.dotnet (Plan 01, no root); the
# absolute path avoids any PATH dependence in CI.
SHELL := /bin/bash
REPO_ROOT := $(shell cd ../.. && pwd)
DOTNET := $(HOME)/.dotnet/dotnet

.PHONY: parity-e2e build restore

restore:
	$(DOTNET) restore tests/ParityE2ETests.csproj

build:
	$(DOTNET) build tests/ParityE2ETests.csproj -c Debug --nologo

# ROW is threaded to the runner via env (read by the xUnit test). --logger "console;verbosity=detailed"
# surfaces the per-row [parity-e2e:csharp] lines. The sweep is serialized by parity-run.sh (W2).
parity-e2e:
	@ROW="$(ROW)" $(REPO_ROOT)/scripts/phase178/parity-run.sh csharp -- \
		$(DOTNET) test tests/ParityE2ETests.csproj -c Debug --nologo \
		--logger "console;verbosity=detailed"
