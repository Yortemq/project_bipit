import logging


def setup_logger():
    logger = logging.getLogger("my_app")
    logger.setLevel(logging.DEBUG)

    ch = logging.FileHandler("log.txt")
    ch.setLevel(logging.DEBUG)

    formatter = logging.Formatter("%(asctime)s - %(filename)s - %(name)s - %(levelname)s - information: %(message)s")
    ch.setFormatter(formatter)

    logger.addHandler(ch)

    return logger


logger = setup_logger()
