from typing import Literal
from pathlib import Path
from time import time
from pynput import mouse, keyboard
from pynput.keyboard import Key, KeyCode

from utils.keys import keyparser


ACTION_TYPES = Literal[
    'increment',
    'click',
    'key',
    'command',
    'wait',
    'typewrite'
]

WAIT_CONSTANT = 1 # 1 second
MOD_KEYS = [
    Key.shift, Key.shift_l, Key.shift_r,
    Key.ctrl, Key.ctrl_l, Key.ctrl_r,
    Key.alt, Key.alt_l, Key.alt_r,
    Key.caps_lock,
]

def delta_time():
    """Return the time passed until last call of delta_time"""
    last_time = time()
    yield 0
    while True:
        current_time = time()
        yield current_time - last_time
        last_time = current_time


class Action():
    def __init__(self, name: ACTION_TYPES, time: float, *args):
        self.name = name
        self.time = time
        self.args = args

    def __str__(self):
        return f'{self.name};{round(self.time, 2)};{";".join(map(str,self.args))}'


class Recorder():
    @staticmethod
    def with_parsed_key(method):
        """Recives the key from pynput and convert to str or Key that reused
        It handles the cases when a modifier as ctrl return caracters as hex
        code like: <ctrl>+a return <ctrl> than '\\x01'"""
        def wrapper(self, key):
            pkey = keyparser(key)
            if pkey is None:
                print(key)
            return method(self, pkey)
        return wrapper

    def __init__(self, file: Path) -> None:
        self.file = file
        self.__state: int = 0
        self.__keylist = list()
        self.__queue: list[Action] = list()
        self.__keyboard_listener = keyboard.Listener(
            on_press=self.__on_press,
            on_release=self.__on_release
        )
        self.__mouse_listener = mouse.Listener(on_click=self.__on_click)

    def start(self):
        self.__state: int = 0
        self.__keylist = list()
        self.__queue: list[Action] = list()
        self.__time_generator = delta_time()
        self.__mouse_listener.start()
        self.__keyboard_listener.start()

    def stop(self):
        self.__mouse_listener.stop()
        self.__keyboard_listener.stop()
        self.__time_generator.close()
        self.__write_on_file()
    
    def __write_on_file(self):
        if self.__queue[-1].name == 'click':
            self.__queue.pop() # remove last click: (click to stop)
            self.__queue.pop()
        with self.file.open('w') as file:
            wait_count = 0
            for action in self.__queue:
                # merge waiting times
                if action.name == 'wait':
                    wait_count += 1
                    continue
                if wait_count > 0:
                    wait_merge = Action('wait', wait_count*WAIT_CONSTANT)
                    wait_count = 0
                    print(wait_merge, file=file)
                print(action, file=file)
            # if file end in a wait
            if wait_count > 0:
                wait_merge = Action('wait', wait_count*WAIT_CONSTANT)
                wait_count = 0
                print(wait_merge, file=file)

    @with_parsed_key
    def __on_press(self, key):
        if self.__state < 0:
            if key == ' ': # Key.space if easier to play later then ' '
                key = Key.space
            if key not in self.__keylist:
                self.__keylist.append(key)
            self.__command(self.__keylist)
            self.__state -= 1
            return
        if type(key) is str:
            self.__keylist.append(key)
            self.__state += 1
            return
        if self.__state > 0:
            if key is Key.backspace:
                self.__keylist.pop()
                self.__state -= 1
                return
            self.__typewrite(self.__keylist)
            self.__keylist.clear()
            self.__state = 0
        # recorder commands
        if key == Key.insert:
            self.__increment()
            return
        if key == Key.pause:
            self.__pause()
            return
        self.__keylist.append(key)
        self.__command(self.__keylist)
        self.__state = -1

    @with_parsed_key
    def __on_release(self, key):
        if self.__state < 0:
            if key == ' ':
                key = Key.space
            if key in MOD_KEYS:
                self.__keylist.clear()
                self.__state = 0
                return
            try:
                self.__keylist.remove(key)
                self.__state += 1
            except ValueError:
                pass

    def __on_click(self, x: int, y: int, button: mouse.Button, pressed: bool):
        if self.__state > 0:
            self.__typewrite(self.__keylist)
            self.__keylist = list()
            self.__state = 0
        self.__click(x, y, button, pressed)

    def __command(self, command_list) -> None:
        """Add commmand to queue"""
        action = Action('command', self.__timer(), *command_list)
        self.__queue.append(action)

    def __increment(self):
        """Add increment to queue"""
        action = Action('increment', self.__timer())
        self.__queue.append(action)

    def __pause(self):
        """Add pause to queue"""
        action = Action('wait', WAIT_CONSTANT)
        self.__queue.append(action)

    def __typewrite(self, text: list[str]) -> None:
        """Add typewrite to queue"""
        action = Action('typewrite', self.__timer(), ''.join(text))
        self.__queue.append(action)

    def __click(self, x, y, button, state):
        """Add click to queue"""
        action = Action('click', self.__timer(), x, y, button, state)
        self.__queue.append(action)

    def __timer(self):
        return next(self.__time_generator)
