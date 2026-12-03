# MIT License (MIT)
# Copyright (c) 2020 Mike Teachman
# Copyright (c) 2021 Eric Moyer
# https://opensource.org/licenses/MIT

# Platform-specific MicroPython code for the rotary encoder module
# Raspberry Pi Pico implementation

# Documentation:
#   https://github.com/MikeTeachman/micropython-rotary

from machine import Pin, disable_irq, enable_irq
from micropython import schedule
from utime import ticks_diff, ticks_us
from rotary import Rotary, _trigger

IRQ_RISING_FALLING = Pin.IRQ_RISING | Pin.IRQ_FALLING
# Signed quarter-step for each pair of adjacent CLK/DT states.
_QUARTER_STEPS = ((0, 1, -1, 0), (-1, 0, 0, 1), (1, 0, 0, -1), (0, -1, 1, 0))


class RotaryIRQ(Rotary):
    def __init__(
        self,
        pin_num_clk,
        pin_num_dt,
        min_val=0,
        max_val=10,
        incr=1,
        reverse=False,
        range_mode=Rotary.RANGE_UNBOUNDED,
        pull_up=False,
        half_step=False,
        invert=False,
        hard_irq=False,
        debounce_us=0,
        settle_us=0,
    ):
        if settle_us and (debounce_us <= 0 or half_step or settle_us < debounce_us):
            raise ValueError("Detent settling requires a debounced full-step encoder")
        super().__init__(min_val, max_val, incr, reverse, range_mode, half_step, invert)
        self._hard_irq = hard_irq
        self._debounce_us = debounce_us
        self._settle_us = settle_us
        self._idle_pins = 0 if invert else 3
        self._irq_handler = self._capture_filtered_pins if debounce_us else self._process_rotary_pins

        if pull_up:
            self._pin_clk = Pin(pin_num_clk, Pin.IN, Pin.PULL_UP)
            self._pin_dt = Pin(pin_num_dt, Pin.IN, Pin.PULL_UP)
        else:
            self._pin_clk = Pin(pin_num_clk, Pin.IN)
            self._pin_dt = Pin(pin_num_dt, Pin.IN)

        self._hal_enable_irq()

    def _notify_listeners(self):
        if self._hard_irq:
            schedule(_trigger, self)
        else:
            super()._notify_listeners()

    def _read_pin_state(self):
        return (self._pin_clk.value() << 1) | self._pin_dt.value()

    def _commit_stable_state(self, now):
        if (self._candidate_pins != self._stable_pins
                and ticks_diff(now, self._candidate_since) >= self._debounce_us):
            previous = self._stable_pins
            self._stable_pins = self._candidate_pins
            if self._settle_us:
                self._track_detent(previous, self._stable_pins)
            else:
                self._process_pin_state(self._stable_pins)

    def _track_detent(self, previous, state):
        if not self._detent_valid:
            return
        step = _QUARTER_STEPS[previous][state]
        if not step:
            # Both pins changed together. Wait for a quiet detent to resync.
            self._detent_valid = False
            return
        self._quarter_steps += step
        if state == self._idle_pins:
            if self._quarter_steps == 4:
                self._pending_detents += 1
            elif self._quarter_steps == -4:
                self._pending_detents -= 1
            self._quarter_steps = 0

    def _settle_detents(self, now):
        if (self._settle_us and self._candidate_pins == self._idle_pins
                and ticks_diff(now, self._candidate_since) >= self._settle_us):
            if self._pending_detents:
                self._apply_increment(self._pending_detents * self._incr)
                self._pending_detents = 0
            self._quarter_steps = 0
            self._detent_valid = True

    def _capture_filtered_pins(self, pin):
        state = self._read_pin_state()
        if state != self._candidate_pins:
            now = ticks_us()
            self._commit_stable_state(now)
            self._settle_detents(now)
            self._candidate_pins = state
            self._candidate_since = now

    def value(self):
        if self._debounce_us:
            # The final state of a detent has no next edge to confirm it.
            irq_state = disable_irq()
            try:
                if self._read_pin_state() == self._candidate_pins:
                    now = ticks_us()
                    self._commit_stable_state(now)
                    self._settle_detents(now)
            finally:
                enable_irq(irq_state)
        return self._value

    def _enable_clk_irq(self):
        self._pin_clk.irq(self._irq_handler, IRQ_RISING_FALLING, hard=self._hard_irq)

    def _enable_dt_irq(self):
        self._pin_dt.irq(self._irq_handler, IRQ_RISING_FALLING, hard=self._hard_irq)

    def _disable_clk_irq(self):
        self._pin_clk.irq(None, 0)

    def _disable_dt_irq(self):
        self._pin_dt.irq(None, 0)

    def _hal_get_clk_value(self):
        return self._pin_clk.value()

    def _hal_get_dt_value(self):
        return self._pin_dt.value()

    def _hal_enable_irq(self):
        if self._debounce_us:
            self._stable_pins = self._candidate_pins = self._read_pin_state()
            self._candidate_since = ticks_us()
            self._pending_detents = 0
            self._quarter_steps = 0
            self._detent_valid = self._stable_pins == self._idle_pins
        self._enable_clk_irq()
        self._enable_dt_irq()

    def _hal_disable_irq(self):
        self._disable_clk_irq()
        self._disable_dt_irq()

    def _hal_close(self):
        self._hal_disable_irq()
