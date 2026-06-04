from typing import Generic, TypeVar, Callable

Input = TypeVar("Input")
Output = TypeVar("Output")
NextOutput = TypeVar("NextOutput")


class Runnable(Generic[Input, Output]):
    def __init__(self, func: Callable[[Input], Output]):
        self.func = func

    def invoke(self, value: Input) -> Output:
        return self.func(value)

    def __or__(self, next_step: "Runnable[Output, NextOutput]") -> "Runnable[Input, NextOutput]":
        def chained(value: Input) -> NextOutput:
            return next_step.invoke(self.invoke(value))

        return Runnable(chained)