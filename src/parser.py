"""Разбор учебного конфигурационного языка (вариант 26).

Модуль читает текст конфигурации, вычисляет константные
выражения на этапе трансляции и возвращает корневой словарь.
Интерфейс командной строки и вывод в YAML реализуются отдельно.
"""
import sys
from lark import Lark, Transformer, v_args, Discard
from lark.exceptions import VisitError

conf_grammar = r"""
    ?start: dict

    ?value: NUMBER | STRING | dict | "|" expr "|" 

    NUMBER: /\d+/

    ?dict: assign* "begin" pair* "end" -> make_dict

    ?pair: name ":=" value ";"

    ?name: /[A-Za-z][A-Za-z0-9]*/
    
    ?assign: "var" name value -> assign_var

    ?expr: (STRING | OPER | NUMBER | var_ref)+ -> calc

    var_ref: name -> get_var

    OPER.1: "+" | "ord" | "print"

    STRING: /"[^"]*"/
    
    %import common.WS

    %ignore WS
"""

class LangError(Exception):
    """Пользовательское исключение для представления ошибки языка."""
    pass

@v_args(inline=True)
class ConfTransformer(Transformer):
    """Преобразует дерево разбора в значения и словари.

    Константы класса:
        MAX_SINGLE_CHAR_LEN: максимальная длина строки для функции ord()
        SECOND_FROM_TOP: индекс предпоследнего элемента в стеке
        TOP: индекс последнего элемента в стеке
        EXPECTED_STACK_SIZE: ожидаемый размер стека после вычисления
    """
    MAX_SINGLE_CHAR_LEN = 1
    SECOND_FROM_TOP = -2
    TOP = -1
    EXPECTED_STACK_SIZE = 1
    MIN_ADD_OPERANDS = 2

    def __init__(self):
        """Инициализирует пустую таблицу констант."""
        self.vars = {}

    def NUMBER(self, tok):
        """Числовой литерал как целое."""
        return int(tok)

    def STRING(self, tok):
        """Строка без внешних кавычек."""
        return tok[1:-1]

    def OPER(self, tok):
        """Имя операции или функции."""
        return tok.value

    def make_dict(self, *pairs):
        """Словарь из пар `имя := значение;`."""
        return {str(p.children[0]): p.children[1] for p in pairs}

    def assign_var(self, name, value):
        """Объявление константы; в итоговое дерево не попадает."""
        self.vars[name] = value
        return Discard

    def get_var(self, name):
        """Значение ранее объявленной константы."""
        try:
            return self.vars[name]
        except KeyError:
            raise LangError(f"Variable not found: {name}")

    def _add(self, stack):
        """Сложение двух чисел."""
        if len(stack) < self.MIN_ADD_OPERANDS:
            raise LangError("Not enough operands for addition")
        x = stack.pop(self.SECOND_FROM_TOP)
        y = stack.pop(self.TOP)
        if type(x) is not int or type(y) is not int:
            raise LangError("Addition is allowed only between numbers")
        stack.append(x + y)

    def _ord(self, stack):
        """Код символа из односимвольной строки."""
        if not stack:
            raise LangError("Not enough operands for ord")
        x = stack.pop(self.TOP)
        if type(x) is not str or len(x) != self.MAX_SINGLE_CHAR_LEN:
            raise LangError("Ord is used only for single-character strings")
        stack.append(ord(x))

    def _print(self, stack):
        """Вывод значения в stderr без снятия со стека."""
        if not stack:
            raise LangError("Not enough operands for print")
        print(stack[self.TOP], file=sys.stderr)

    def calc(self, *args):
        """Постфиксное вычисление выражения в |...|."""
        stack = []
        for arg in args:
            if arg == "+":
                self._add(stack)
            elif arg == "ord":
                self._ord(stack)
            elif arg == "print":
                self._print(stack)
            else:
                stack.append(arg)
        if len(stack) != self.EXPECTED_STACK_SIZE:
            raise LangError("Expression is incorrect")
        return stack[0]

def parse(line: str):
    """Разбирает текст конфигурации и возвращает словарь.

    Args:
        line: текст конфигурации на учебном языке

    Returns:
        Словарь с результатами разбора

    Raises:
        LangError: если найдена семантическая ошибка
        (необъявленная переменная и т.д.)
    """
    conf_parser = Lark(conf_grammar, parser='lalr')
    try:
        return ConfTransformer().transform(conf_parser.parse(line))
    except VisitError as e:
        raise e.orig_exc from None