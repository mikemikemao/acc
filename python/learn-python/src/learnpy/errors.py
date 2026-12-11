"""自定义异常，统一业务错误出口。"""


class LearnpyError(Exception):
    """learnpy 所有业务异常的基类。"""


class ParseError(LearnpyError):
    """输入格式不合法。"""


class EmptyInputError(LearnpyError):
    """输入为空。"""