ifeq ($(OS),Windows_NT)
  PYTHON ?= python
else
  PYTHON ?= python3
endif

UPDATE_GUIDE := src/update_guide.py
FLASH_VIL    := src/flash_vil.py

LAYER ?= 0
FROM  ?= examples/split-columnar/sofle/sofle.vil

FLASH_FLAGS :=
ifeq ($(FORCE),1)
  FLASH_FLAGS += --force
endif
ifdef VID
  FLASH_FLAGS += --vid $(VID)
endif
ifdef PID
  FLASH_FLAGS += --pid $(PID)
endif
ifdef DEV
  FLASH_FLAGS += --path $(DEV)
endif

.DEFAULT_GOAL := help

.PHONY: help test new-keyboard guides check layer watch install-watcher uninstall-watcher watcher-status watcher-logs list check-compat dry-run flash verify

help: ## Show available Make targets
	@echo "Vial Keyboard Configuration Hub — Makefile commands"
	@echo ""
	@echo "Setup:"
	@echo "  make new-keyboard NAME=sofle [FROM=examples/split-columnar/sofle/sofle.vil]"
	@echo "      Create keyboards/<NAME>/<NAME>.vil from an example and generate its guide"
	@echo ""
	@echo "Documentation & Guides:"
	@echo "  make guides [VIL=path/to/file.vil]        Generate/update Markdown guides"
	@echo "  make check  [VIL=path/to/file.vil]        Verify all guides are up to date (CI/pre-commit)"
	@echo "  make layer  [LAYER=0] [VIL=...]           Print a layer ASCII diagram in the terminal"
	@echo ""
	@echo "Automatic Guide Watcher:"
	@echo "  make watch                                Run recursive real-time watcher in foreground"
	@echo "  make install-watcher                      Install & start Linux systemd user service"
	@echo "  make uninstall-watcher                    Stop and remove Linux systemd user service"
	@echo "  make watcher-status                       Show Linux systemd watcher service status"
	@echo "  make watcher-logs                         Follow live logs of the systemd watcher"
	@echo ""
	@echo "Flashing & Verification (USB HID):"
	@echo "  make list                                 List connected Vial keyboards"
	@echo "  make check-compat [VIL=...] [FORCE=1]     Run pre-flash compatibility test (read-only)"
	@echo "  make dry-run [VIL=...] [FORCE=1]          Preview pending changes (read-only)"
	@echo "  make flash   [VIL=...] [FORCE=1]          Flash changed entries and verify read-back"
	@echo "  make verify  [VIL=...]                    Verify keyboard matches .vil (exit 0/1)"
	@echo ""
	@echo "Testing:"
	@echo "  make test                                 Run the full automated test & safety suite"
	@echo ""
	@echo "Optional flags: VIL=<path>  FORCE=1  VID=0x....  PID=0x....  DEV=/dev/hidrawX  PYTHON=python3"

test: ## Run the full automated unit & safety test suite
	$(PYTHON) -m unittest discover -s tests -v

new-keyboard: ## Create keyboards/<NAME>/<NAME>.vil from an example template
	@$(PYTHON) -c "import shutil, sys; from pathlib import Path; name = sys.argv[1].strip(); src = Path(sys.argv[2]); \
		sys.exit('Usage: make new-keyboard NAME=<name> [FROM=examples/<category>/<board>/<board>.vil]') if not name else None; \
		sys.exit(f'ERROR: Template not found: {src}') if not src.is_file() else None; \
		dst_dir = Path('keyboards') / name; dst = dst_dir / f'{name}.vil'; \
		sys.exit(f'ERROR: {dst} already exists (refusing to overwrite).') if dst.exists() else None; \
		dst_dir.mkdir(parents=True, exist_ok=True); shutil.copy2(src, dst); \
		print(f'CREATED: {dst} (copied from {src})')" "$(NAME)" "$(FROM)"
	@$(PYTHON) $(UPDATE_GUIDE) keyboards/$(NAME)/$(NAME).vil

guides: ## Generate or update Markdown guides for all .vil files (or VIL=...)
	$(PYTHON) $(UPDATE_GUIDE) $(VIL)

check: ## Check whether all Markdown guides are up to date
	$(PYTHON) $(UPDATE_GUIDE) --check $(VIL)

layer: ## Print ASCII diagram for LAYER (default: 0)
	$(PYTHON) $(UPDATE_GUIDE) --layer $(LAYER) $(VIL)

watch: ## Watch examples/ and keyboards/ recursively in foreground
	$(PYTHON) $(UPDATE_GUIDE) --watch $(VIL)

install-watcher: ## Install and start the Linux systemd user watcher service
	$(PYTHON) $(UPDATE_GUIDE) --install-service

uninstall-watcher: ## Stop and remove the Linux systemd user watcher service
	$(PYTHON) $(UPDATE_GUIDE) --uninstall-service

watcher-status: ## Show status of the Linux systemd watcher service
	$(PYTHON) $(UPDATE_GUIDE) --service-status

watcher-logs: ## Follow live logs of the Linux systemd watcher service
	journalctl --user -u vial-guide-watcher.service -f

list: ## List detected Vial keyboards
	$(PYTHON) $(FLASH_VIL) --list $(FLASH_FLAGS)

check-compat: ## Test compatibility between .vil and connected keyboard without writing
	$(PYTHON) $(FLASH_VIL) --check-compat $(FLASH_FLAGS) $(VIL)

dry-run: ## Preview pending changes without writing to the keyboard
	$(PYTHON) $(FLASH_VIL) --dry-run $(FLASH_FLAGS) $(VIL)

flash: ## Flash changed entries to the keyboard and verify read-back
	$(PYTHON) $(FLASH_VIL) $(FLASH_FLAGS) $(VIL)

verify: ## Check whether the keyboard matches the .vil file
	$(PYTHON) $(FLASH_VIL) --verify $(FLASH_FLAGS) $(VIL)
