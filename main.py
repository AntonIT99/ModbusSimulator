from shell import Shell
from utils import FORMAT, CONSOLE_LEVEL, FILE_LEVEL, LOG_FILE, log
import logging


if __name__ == '__main__':

    # log initialization
    log.setLevel(FILE_LEVEL if FILE_LEVEL < CONSOLE_LEVEL else CONSOLE_LEVEL)
    formatter = logging.Formatter(FORMAT)

    file_handler = logging.FileHandler(LOG_FILE, mode='w', encoding='utf-8')
    file_handler.setLevel(FILE_LEVEL)
    file_handler.setFormatter(formatter)
    log.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(CONSOLE_LEVEL)
    console_handler.setFormatter(formatter)
    log.addHandler(console_handler)

    Shell().cmdloop()


