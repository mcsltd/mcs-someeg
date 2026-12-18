import functools
import time
import logging

def calc_execution_time(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        st = time.time()
        result = func(*args, **kwargs)
        ft = time.time() - st
        logging.debug(f"Время выполнения {func}: {ft} с")
        return result
    return wrapper
