"""
Modern, professional dialogs and loading modals for the Substitution Management System.
Includes the multi-step animated loading screen for automated substitutions.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import queue
import time
import datetime
import config
from config import Button, IS_MAC, IS_WINDOWS, FONT_FAMILY
import substitution
import leave
import database

class AutoSubstitutionProgressDialog(tk.Toplevel):
    """
    Modern, high-performance loading and progress modal for 1-Click Automated Substitution.
    Displays real-time step evaluation, progress bar, KPI count badges, and live execution console.
    Executes in a non-blocking background thread with safe Tkinter GUI updates.
    """
    def __init__(self, parent, sub_date_str, target_absent_teacher_id=None, assigned_by="ADMIN", on_complete_callback=None):
        super().__init__(parent)
        self.parent = parent
        self.sub_date_str = sub_date_str
        self.target_absent_teacher_id = target_absent_teacher_id
        self.assigned_by = assigned_by
        self.on_complete_callback = on_complete_callback

        self.title("⚡ Automated Substitution Allocation Engine")
        self.configure(bg="#F8FAFC")
        self.transient(parent)
        self.grab_set()

        # Responsive sizing
        config.setup_adaptive_window(
            self,
            base_width=620,
            base_height=490,
            min_width=520,
            min_height=420,
            allow_resize=False
        )

        self.is_running = True
        self.stats = {"assigned": 0, "skipped": 0, "unassigned": 0}
        self.total_slots = 0
        self.summary_list = []
        self._queue = queue.Queue()   # thread-safe channel: worker → main thread

        self._build_ui()
        self._start_worker()

    def _build_ui(self):
        # 1. Header Banner (Deep Slate Navy)
        hdr_frame = tk.Frame(self, bg="#0F172A", padx=18, pady=12)
        hdr_frame.pack(fill=tk.X)

        title_row = tk.Frame(hdr_frame, bg="#0F172A")
        title_row.pack(fill=tk.X)

        lbl_icon = tk.Label(
            title_row,
            text="⚡",
            font=(FONT_FAMILY, 16),
            fg="#F59E0B",
            bg="#0F172A"
        )
        lbl_icon.pack(side=tk.LEFT, padx=(0, 8))

        lbl_title = tk.Label(
            title_row,
            text="Intelligent Substitution Allocation Engine",
            font=(FONT_FAMILY, 13, "bold"),
            fg="#FFFFFF",
            bg="#0F172A"
        )
        lbl_title.pack(side=tk.LEFT)

        self.lbl_badge = tk.Label(
            title_row,
            text="● ALLOCATING",
            font=(FONT_FAMILY, 8, "bold"),
            fg="#10B981",
            bg="#064E3B",
            padx=8,
            pady=3
        )
        self.lbl_badge.pack(side=tk.RIGHT)

        lbl_sub = tk.Label(
            hdr_frame,
            text=f"Target Date: {self.sub_date_str}  •  CBSE Non-Overlapping & Workload Balancing Rules",
            font=(FONT_FAMILY, 9),
            fg="#94A3B8",
            bg="#0F172A"
        )
        lbl_sub.pack(anchor=tk.W, pady=(4, 0))

        # 5. Bottom Action Bar (Pinned to BOTTOM first so it is never clipped or pushed off screen)
        self.bot_bar = tk.Frame(self, bg="#FFFFFF", bd=1, relief=tk.SOLID, highlightbackground="#E2E8F0", highlightthickness=1, padx=16, pady=10)
        self.bot_bar.pack(side=tk.BOTTOM, fill=tk.X)

        self.lbl_bot_hint = tk.Label(
            self.bot_bar,
            text="⚡ Evaluating teachers with workload-balancing & leave protection...",
            font=(FONT_FAMILY, 9),
            fg="#64748B",
            bg="#FFFFFF"
        )
        self.lbl_bot_hint.pack(side=tk.LEFT)

        self.btn_done = Button(
            self.bot_bar,
            text="✔ Close & View Results",
            font=config.FONT_BODY_BOLD,
            bg=config.COLOR_ACCENT,
            fg="white",
            bd=0,
            cursor="hand2",
            padx=14,
            command=self._on_close
        )
        # Initially hidden until worker completes

        # Main Body Container (Expands in remaining available height)
        body = tk.Frame(self, bg="#F8FAFC", padx=16, pady=12)
        body.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # 2. Progress Card
        prog_card = tk.Frame(body, bg="#FFFFFF", bd=1, relief=tk.SOLID, highlightbackground="#E2E8F0", highlightthickness=1, padx=14, pady=10)
        prog_card.pack(fill=tk.X, pady=(0, 10))

        self.lbl_status_step = tk.Label(
            prog_card,
            text="Initializing substitution engine and scanning leave records...",
            font=(FONT_FAMILY, 10, "bold"),
            fg="#1E293B",
            bg="#FFFFFF"
        )
        self.lbl_status_step.pack(anchor=tk.W)

        self.prog_bar = ttk.Progressbar(prog_card, orient="horizontal", mode="determinate")
        self.prog_bar.pack(fill=tk.X, pady=(8, 6))

        meta_row = tk.Frame(prog_card, bg="#FFFFFF")
        meta_row.pack(fill=tk.X)

        self.lbl_pct = tk.Label(
            meta_row,
            text="0% Completed (0/0 slots)",
            font=(FONT_FAMILY, 9),
            fg="#64748B",
            bg="#FFFFFF"
        )
        self.lbl_pct.pack(side=tk.LEFT)

        self.lbl_rule_note = tk.Label(
            meta_row,
            text="Strict non-overlapping enforced",
            font=(FONT_FAMILY, 8, "italic"),
            fg="#94A3B8",
            bg="#FFFFFF"
        )
        self.lbl_rule_note.pack(side=tk.RIGHT)

        # 3. KPI Counter Cards Row
        kpi_frame = tk.Frame(body, bg="#F8FAFC")
        kpi_frame.pack(fill=tk.X, pady=(0, 10))

        def create_chip(parent, title, bg_col, fg_col, border_col):
            chip = tk.Frame(parent, bg=bg_col, bd=1, relief=tk.SOLID, highlightbackground=border_col, highlightthickness=1, padx=10, pady=6)
            lbl_num = tk.Label(chip, text="0", font=(FONT_FAMILY, 14, "bold"), fg=fg_col, bg=bg_col)
            lbl_num.pack()
            lbl_lbl = tk.Label(chip, text=title, font=(FONT_FAMILY, 8, "bold"), fg=fg_col, bg=bg_col)
            lbl_lbl.pack()
            return chip, lbl_num

        self.chip_assigned, self.lbl_cnt_assigned = create_chip(kpi_frame, "CONFIRMED ALLOCATIONS", "#ECFDF5", "#065F46", "#A7F3D0")
        self.chip_assigned.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))

        self.chip_skipped, self.lbl_cnt_skipped = create_chip(kpi_frame, "PROTECTED / SKIPPED", "#FFFBEB", "#92400E", "#FDE68A")
        self.chip_skipped.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=3)

        self.chip_unassigned, self.lbl_cnt_unassigned = create_chip(kpi_frame, "NO FREE TEACHER", "#FEF2F2", "#991B1B", "#FECACA")
        self.chip_unassigned.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(6, 0))

        # 4. Real-time Decision Stream Console
        lbl_log_title = tk.Label(body, text="ENGINE ACTIVITY STREAM", font=(FONT_FAMILY, 8, "bold"), fg="#64748B", bg="#F8FAFC")
        lbl_log_title.pack(anchor=tk.W, pady=(0, 3))

        log_card = tk.Frame(body, bg="#0B1120", bd=1, relief=tk.SOLID, highlightbackground="#334155", highlightthickness=1)
        log_card.pack(fill=tk.BOTH, expand=True)

        self.txt_log = tk.Text(
            log_card,
            bg="#0B1120",
            fg="#E2E8F0",
            insertbackground="#FFFFFF",
            font=("Courier New", 9),
            wrap=tk.WORD,
            bd=0,
            padx=10,
            pady=8
        )
        self.txt_log.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scroll_log = ttk.Scrollbar(log_card, orient=tk.VERTICAL, command=self.txt_log.yview)
        scroll_log.pack(side=tk.RIGHT, fill=tk.Y)
        self.txt_log.config(yscrollcommand=scroll_log.set)

        # Configure color tags in log
        self.txt_log.tag_config("TAG_ASSIGNED", foreground="#34D399")
        self.txt_log.tag_config("TAG_SKIPPED", foreground="#FBBF24")
        self.txt_log.tag_config("TAG_UNASSIGNED", foreground="#F87171")
        self.txt_log.tag_config("TAG_INFO", foreground="#94A3B8")
        self.txt_log.tag_config("TAG_COMPLETE", foreground="#60A5FA", font=("Courier New", 9, "bold"))

    def _log(self, text, tag="TAG_INFO"):
        now_str = datetime.datetime.now().strftime("%H:%M:%S")
        line = f"[{now_str}] {text}\n"
        self.txt_log.insert(tk.END, line, tag)
        self.txt_log.see(tk.END)

    def _start_worker(self):
        worker_thread = threading.Thread(target=self._run_engine, daemon=True)
        worker_thread.start()
        # Main thread polls the queue every 50 ms — safe on ALL platforms
        self.after(50, self._poll_queue)

    def _poll_queue(self):
        """Drain the update queue on the main thread. Never touches Tkinter from a worker."""
        try:
            while True:
                msg = self._queue.get_nowait()
                kind = msg[0]
                if kind == "progress":
                    _, step_num, total_steps, slot_info, action_status, detail_msg, stats_dict = msg
                    self._update_progress_ui(step_num, total_steps, slot_info, action_status, detail_msg, stats_dict)
                elif kind == "done":
                    _, assigned, skipped, unassigned, summary = msg
                    self.summary_list = summary
                    self._finalize_ui(assigned, skipped, unassigned)
                    return   # stop polling once complete
                elif kind == "error":
                    _, err_msg = msg
                    self._handle_error(err_msg)
                    return
        except queue.Empty:
            pass
        # Keep polling while still running
        if self.is_running and self.winfo_exists():
            self.after(50, self._poll_queue)

    def _run_engine(self):
        """Background worker — NEVER calls Tkinter directly. All updates go via self._queue."""
        def progress_callback(step_num, total_steps, slot_info, action_status, detail_msg, stats_dict):
            self._queue.put(("progress", step_num, total_steps, slot_info, action_status, detail_msg, stats_dict))
            # Brief sleep so the user can visually track each slot resolving
            time.sleep(0.08)

        try:
            assigned, skipped, unassigned, summary = substitution.auto_assign_all_substitutions_for_date(
                sub_date_str=self.sub_date_str,
                target_absent_teacher_id=self.target_absent_teacher_id,
                assigned_by=self.assigned_by,
                progress_callback=progress_callback
            )
            self._queue.put(("done", assigned, skipped, unassigned, summary))
        except Exception as e:
            self._queue.put(("error", str(e)))


    def _update_progress_ui(self, step_num, total_steps, slot_info, action_status, detail_msg, stats_dict):
        if not self.winfo_exists():
            return

        self.stats = stats_dict
        self.total_slots = total_steps

        # Update KPI labels
        self.lbl_cnt_assigned.config(text=str(stats_dict.get("assigned", 0)))
        self.lbl_cnt_skipped.config(text=str(stats_dict.get("skipped", 0)))
        self.lbl_cnt_unassigned.config(text=str(stats_dict.get("unassigned", 0)))

        # Update Progress Bar
        pct = int((step_num / total_steps * 100)) if total_steps > 0 else (100 if action_status == "COMPLETE" else 0)
        self.prog_bar["value"] = pct
        self.lbl_pct.config(text=f"{pct}% Completed ({step_num}/{total_steps} slots)")

        # Tag determination
        tag_map = {
            "ASSIGNED": "TAG_ASSIGNED",
            "SKIPPED": "TAG_SKIPPED",
            "UNASSIGNED": "TAG_UNASSIGNED",
            "COMPLETE": "TAG_COMPLETE"
        }
        tag = tag_map.get(action_status, "TAG_INFO")

        # Step message
        if slot_info:
            p = slot_info.get("period", "?")
            c = slot_info.get("class_name", "")
            d = slot_info.get("division", "")
            s = slot_info.get("subject", "")
            self.lbl_status_step.config(text=f"Evaluating Period {p} • Class {c}-{d} ({s})...")
        elif action_status == "START":
            self.lbl_status_step.config(text=detail_msg)
        elif action_status == "COMPLETE":
            self.lbl_status_step.config(text="✔ All affected periods processed successfully!")

        self._log(detail_msg, tag=tag)

    def _finalize_ui(self, assigned, skipped, unassigned):
        if not self.winfo_exists():
            return

        self.is_running = False
        self.prog_bar["value"] = 100
        self.lbl_pct.config(text=f"100% Completed ({self.total_slots}/{self.total_slots} slots)")
        self.lbl_badge.config(text="✔ COMPLETE", bg="#065F46", fg="#FFFFFF")
        self.lbl_status_step.config(text=f"✔ Substitution Engine Finished: {assigned} confirmed, {skipped} protected, {unassigned} unassigned.")
        self.lbl_bot_hint.config(text="✨ All eligible slots assigned with zero timetable collisions.")

        self._log(f"\n🎉 ALLOCATION FINISHED: {assigned} confirmed substitution(s), {skipped} protected, {unassigned} unassigned.", "TAG_COMPLETE")

        self.btn_done.pack(side=tk.RIGHT)

        if self.on_complete_callback:
            try:
                self.on_complete_callback()
            except Exception:
                pass

    def _handle_error(self, err_msg):
        if not self.winfo_exists():
            return
        self.is_running = False
        self.lbl_badge.config(text="ERROR", bg="#991B1B", fg="#FFFFFF")
        self._log(f"❌ Engine encountered an error: {err_msg}", "TAG_UNASSIGNED")
        self.btn_done.pack(side=tk.RIGHT)

    def _on_close(self):
        self.destroy()
