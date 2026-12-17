from machine import Pin, PWM
from time import sleep
from time import ticks_us, ticks_add, ticks_diff, sleep_us
import math


class StepperMotor:
    def __init__(self, pwm_pct=0.15, frequency=18_000, mode="full", extra_every=4, min_pwm = 0.35, max_pwm = 0.75, low_speed = 625, high_speed = 1600):
        # Configure the four PWM outputs.
        self.pins_left = [
            #Left wheel pins
            PWM(Pin("GP0", Pin.OUT)),
            PWM(Pin("GP1", Pin.OUT)),
            PWM(Pin("GP2", Pin.OUT)),
            PWM(Pin("GP3", Pin.OUT)),
            ]

        self.pins_right = [
            # right wheel pins
            PWM(Pin("GP4", Pin.OUT)),
            PWM(Pin("GP5", Pin.OUT)),
            PWM(Pin("GP6", Pin.OUT)),
            PWM(Pin("GP7", Pin.OUT)),
        ]


        self.sequence_index = 0



        for output in self.pins_left + self.pins_right:
            output.freq(frequency)

        # Store each step sequence under a separate mode name.
        # PWM duty cycle when an output is active

        self.mode = mode  # default mode is full step'
        self.extra_every = extra_every
        self.min_pwm = min_pwm
        self.max_pwm = max_pwm
        self.low_speed = low_speed
        self.high_speed = high_speed

        if not 0 <= pwm_pct <= 1:
            raise ValueError("pwm_pct must be between 0 and 1")
        val = int(pwm_pct * 65535)
        self.val = val
        self.all_pins = self.pins_left + self.pins_right


        self.full_step_sequence_x_axis = [
            (1, 1, 0, 0,    1, 1, 0, 0),
            (0, 1, 1, 0,    0, 1, 1, 0),
            (0, 0, 1, 1,    0, 0, 1, 1),
            (1, 0, 0, 1,    1, 0, 0, 1),
        ]

        self.full_step_sequence_y_axis = [
            (1, 0, 0, 1,    1, 0, 0, 1),
            (1, 1, 0, 0,    0, 0, 1, 1),
            (0, 1, 1, 0,    0, 1, 1, 0),
            (0, 0, 1, 1,    1, 1, 0, 0),
        ]

        self.half_step_sequence_x_axis = [
            (val, 0, 0, 0, val, 0, 0, 0),    # Step 0
            (val, val, 0, 0, val, val, 0, 0),  # Step 1
            (0, val, 0, 0, 0, val, 0, 0),    # Step 2
            (0, val, val, 0, 0, val, val, 0),  # Step 3
            (0, 0, val, 0, 0, 0, val, 0),    # Step 4
            [0, 0, val, val, 0, 0, val, val],  # Step 5
            [0, 0, 0, val, 0, 0, 0, val],    # Step 6
            [val, 0, 0, val, val, 0, 0, val],  # Step 7
        ]

        self.half_step_sequence_y_axis = [
            [val, 0, 0, 0, 0, 0, 0, val],    # Step 0
            [val, val, 0, 0, 0, 0, val, val],  # Step 1
            [0, val, 0, 0, 0, 0, val, 0],    # Step 2
            [0, val, val, 0, 0, val, val, 0],  # Step 3
            [0, 0, val, 0, 0, val, 0, 0],    # Step 4
            [0, 0, val, val, val, val, 0, 0],  # Step 5
            [0, 0, 0, val, val, 0, 0, 0],    # Step 6
            [val, 0, 0, val, val, 0, 0, val],  # Step 7
        ]

        # Keep track of the currently selected mode.
        self.current_sequence = self.full_step_sequence_x_axis

        # some math needed for turn and distance logic
        self.angle = 1.8  # angle the steppermotor turns. datablad... Fra Jes ppt
        self.diameter = 8  # diameter of wheels in cm
        self.wheelbase = 22.7  # distance between wheels in cm #MÅL BREDRE IKKE ENDELIGT MÅLT MÅL

        self.set_step_mode(mode)

        self.currentstep = 0
        self.left_index = 0
        self.right_index = 0

        self.left_next_step_us = None
        self.right_next_step_us = None


    def set_step_mode(self, mode):
        # Select full, half, or generated microstepping.
        if mode == "full":
            self.current_sequence = self.full_step_sequence_x_axis
        elif mode == "half":
            self.current_sequence = self.half_step_sequence_x_axis
        else:
            raise ValueError("Mode must be 'full' or 'half'.")
        self.mode = mode
        self._update_geometry()

    def _update_geometry(self):
        circum = math.pi * self.diameter  # circumference of the wheel
        turning_circumference = math.pi * self.wheelbase  # circumference of the turning circle
        step_pr = 360 / self.angle  # steps per revolution
        if self.mode != "full":
            step_pr *= 2  # half step mode has twice as many steps per revolution
        self.distPS = circum / step_pr  # distance per step in cm
        self.numStepFT = turning_circumference / self.distPS  # number of


    def set_step(self, step):
        """Apply one step to the selected PWM outputs."""
        for output, duty_cycle in zip(self.all_pins, step):
            output.duty_u16(duty_cycle*self.val)

    def stop(self):
        """Set the PWM duty cycle of all outputs to zero."""
        self.set_step([0, 0, 0, 0, 0, 0, 0, 0])
        self.left_next_step_us = None
        self.right_next_step_us = None

    def _update_pwm(self, delay):
        # converts delay into speed
        speed = 1 / delay  # speed in steps per second
        ratio = (speed - self.low_speed) / (self.high_speed - self.low_speed)
        ratio = max(0, min(1, ratio))  # Clamp ratio between
        pwm = self.min_pwm + ratio * (self.max_pwm - self.min_pwm)
        self.val = int(pwm * 65535)  # Update the PWM duty cycle value based on the new speed

# move_stepper function with smooth movement and extra_every parameter
    def move_stepper(self, steps, direction="forward", delay=0.005, smooth=True, extra_every=None):
        if extra_every is None:
            extra_every = self.extra_every
        if direction not in ["forward", "backward", "left", "right", "forwardright", "forwardleft", "backwardright", "backwardleft"]:
            raise ValueError("Direction must be 'forward', 'backward', 'left', 'or 'right', 'forwardright', 'forwardleft', 'backwardright', or 'backwardleft'.")
        sequence = list(self.current_sequence)
        if direction == "backward":
            sequence = list(reversed(sequence))
        if direction == "left":
            if self.mode == "full":
                sequence = self.full_step_sequence_y_axis
            else:
                sequence = self.half_step_sequence_y_axis
        if direction == "right":
            if self.mode == "full":
                sequence = list(reversed(self.full_step_sequence_y_axis))
            else:
                sequence = list(reversed(self.half_step_sequence_y_axis))
        if direction == "backwardright":
            sequence = list(reversed(self.half_step_sequence_x_axis))
        if direction == "backwardleft":
            sequence = list(reversed(self.half_step_sequence_x_axis))

        seq_length = len(sequence)
        self.left_index %= seq_length
        self.right_index %= seq_length
        total_steps = int(abs(steps))

        delay_us = int(delay * 1_000_000)  # Convert delay from seconds to microseconds


        self._update_pwm(delay)

        if extra_every <= 1:
            inner_delay_us = 0
        else:
            inner_delay_us = int(delay_us*(extra_every/(extra_every-1)))

        if smooth and direction == "forwardright":
            left_delay_us = delay_us
            right_delay_us = inner_delay_us
        elif smooth and direction == "forwardleft":
            left_delay_us = inner_delay_us
            right_delay_us = delay_us
        elif smooth and direction == "backwardright":
            left_delay_us = delay_us
            right_delay_us = inner_delay_us
        elif smooth and direction == "backwardleft":
            left_delay_us = inner_delay_us
            right_delay_us = delay_us
        else:
            left_delay_us = delay_us
            right_delay_us = delay_us

        now = ticks_us()
        if left_delay_us == 0:
            self.left_next_step_us = None
        elif self.left_next_step_us is None or ticks_diff(now, self.left_next_step_us) > 5000:
            self.left_next_step_us = now

        if right_delay_us == 0:
            self.right_next_step_us = None
        elif self.right_next_step_us is None or ticks_diff(now, self.right_next_step_us) > 5000:
            self.right_next_step_us = now



        outer_steps = 0
        while outer_steps < total_steps:
            if left_delay_us == 0:
                next_us = self.right_next_step_us
            elif right_delay_us == 0:
                next_us = self.left_next_step_us
            elif ticks_diff(self.left_next_step_us, self.right_next_step_us) <= 0:
                next_us = self.left_next_step_us
            else:
                next_us = self.right_next_step_us

            wait = ticks_diff(next_us, ticks_us())
            if wait > 0:
                sleep_us(wait)

            now = ticks_us()
            if left_delay_us > 0 and ticks_diff(now, self.left_next_step_us) >= 0:
                self.left_index = ((self.left_index + 1) % seq_length)
                self.left_next_step_us = ticks_add(self.left_next_step_us, left_delay_us)
                if left_delay_us == delay_us:
                    outer_steps += 1

            if right_delay_us > 0 and ticks_diff(now, self.right_next_step_us) >= 0:
                self.right_index = ((self.right_index + 1) % seq_length)
                self.right_next_step_us = ticks_add(self.right_next_step_us, right_delay_us)
                if left_delay_us != delay_us:
                    outer_steps += 1

            self.set_step(sequence[self.left_index][0:4] + sequence[self.right_index][4:8])
            self.currentstep += 1

    def getAngle(self):
        angle = int(round((self.currentstep/self.numStepFT) * 360))
        return angle

    def turn(self, degree):
        steps = int(round((degree / 360) * self.numStepFT))
        return steps

    def move_distance(self, distance_cm):
        steps = distance_cm / self.distPS
        return steps
