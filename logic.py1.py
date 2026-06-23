#  LOGIC

class Node:
    def evaluate(self, variables):
        pass

    def __str__(self):
        pass

    def simplify(self):
        pass

    def is_constant(self):
        pass


class NumberNode(Node):
    def __init__(self, value):
        self.value = value

    def evaluate(self, variables):
        return self.value

    def __str__(self):
        return str(self.value)

    def simplify(self):
        return NumberNode(self.value)

    def is_constant(self):
        return True


class VariableNode(Node):
    def __init__(self, name):
        self.name = name

    def evaluate(self, variables):
        if self.name not in variables:
            raise ValueError(f"Переменная '{self.name}' не определена")
        return variables[self.name]

    def __str__(self):
        return self.name

    def simplify(self):
        return VariableNode(self.name)

    def is_constant(self):
        return False


class BinaryOperationNode(Node):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right

    def evaluate(self, variables):
        left_val = self.left.evaluate(variables)
        right_val = self.right.evaluate(variables)

        if self.op == '+':
            return left_val + right_val
        elif self.op == '-':
            return left_val - right_val
        elif self.op == '*':
            return left_val * right_val
        elif self.op == '/':
            if right_val == 0:
                raise ZeroDivisionError("Деление на ноль")
            return left_val / right_val
        else:
            raise ValueError(f"Неизвестная операция: {self.op}")

    def __str__(self):
        left_str = str(self.left)
        right_str = str(self.right)

        if isinstance(self.left, BinaryOperationNode):
            if self.op in '+-' and self.left.op in '*/':
                left_str = f"({left_str})"
        if isinstance(self.right, BinaryOperationNode):
            if self.op in '+-' and self.right.op in '*/':
                right_str = f"({right_str})"
            if self.op in '*/' and self.right.op in '+-':
                right_str = f"({right_str})"
            if self.op == '-' and isinstance(self.right, BinaryOperationNode):
                right_str = f"({right_str})"

        return f"{left_str}{self.op}{right_str}"

    def simplify(self):
        left = self.left.simplify()
        right = self.right.simplify()

        if left.is_constant() and right.is_constant():
            try:
                result = BinaryOperationNode(left, self.op, right).evaluate({})
                return NumberNode(result)
            except:
                pass

        if self.op == '+':
            if isinstance(right, NumberNode) and right.value == 0:
                return left
            if isinstance(left, NumberNode) and left.value == 0:
                return right

        if self.op == '-' and isinstance(right, NumberNode) and right.value == 0:
            return left

        if self.op == '*':
            if isinstance(right, NumberNode) and right.value == 0:
                return NumberNode(0)
            if isinstance(left, NumberNode) and left.value == 0:
                return NumberNode(0)

        if self.op == '*':
            if isinstance(right, NumberNode) and right.value == 1:
                return left
            if isinstance(left, NumberNode) and left.value == 1:
                return right

        if self.op == '/' and isinstance(right, NumberNode) and right.value == 1:
            return left

        if self.op == '-' and self._is_equal(left, right):
            return NumberNode(0)

        if self.op == '/' and self._is_equal(left, right):
            return NumberNode(1)

        distributive = self._apply_distributive_law(left, right)
        if distributive:
            return distributive

        return BinaryOperationNode(left, self.op, right)

    def _is_equal(self, node1, node2):
        if type(node1) != type(node2):
            return False

        if isinstance(node1, NumberNode):
            return node1.value == node2.value

        if isinstance(node1, VariableNode):
            return node1.name == node2.name

        if isinstance(node1, BinaryOperationNode):
            return (node1.op == node2.op and
                    self._is_equal(node1.left, node2.left) and
                    self._is_equal(node1.right, node2.right))

        return False

    def _apply_distributive_law(self, left, right):
        if isinstance(left, BinaryOperationNode) and left.op == '*':
            if isinstance(right, BinaryOperationNode) and right.op == '*':
                common = None
                f1 = None
                f2 = None

                if self._is_equal(left.right, right.right):
                    common = left.right
                    f1 = left.left
                    f2 = right.left
                elif self._is_equal(left.right, right.left):
                    common = left.right
                    f1 = left.left
                    f2 = right.right
                elif self._is_equal(left.left, right.right):
                    common = left.left
                    f1 = left.right
                    f2 = right.left
                elif self._is_equal(left.left, right.left):
                    common = left.left
                    f1 = left.right
                    f2 = right.right

                if common:
                    inner = BinaryOperationNode(f1, self.op, f2)
                    return BinaryOperationNode(inner, '*', common)

        return None

    def is_constant(self):
        return self.left.is_constant() and self.right.is_constant()


class UnaryOperationNode(Node):
    def __init__(self, op, child):
        self.op = op
        self.child = child

    def evaluate(self, variables):
        child_val = self.child.evaluate(variables)
        if self.op == '-':
            return -child_val
        raise ValueError(f"Неизвестная унарная операция: {self.op}")

    def __str__(self):
        if isinstance(self.child, (NumberNode, VariableNode)):
            return f"{self.op}{self.child}"
        return f"{self.op}({self.child})"

    def simplify(self):
        child = self.child.simplify()

        if self.op == '-' and child.is_constant():
            try:
                val = -child.evaluate({})
                return NumberNode(val)
            except:
                pass

        if self.op == '-' and isinstance(child, UnaryOperationNode) and child.op == '-':
            return child.child

        return UnaryOperationNode(self.op, child)

    def is_constant(self):
        return self.child.is_constant()


class ExpressionTree:
    def __init__(self, root=None):
        self.root = root

    def evaluate(self, variables=None):
        if variables is None:
            variables = {}
        if self.root is None:
            raise RuntimeError("Дерево пусто")
        return self.root.evaluate(variables)

    def simplify(self):
        if self.root is None:
            return self
        return ExpressionTree(self.root.simplify())

    def __str__(self):
        if self.root is None:
            return ""
        return str(self.root)


#  PARSER

class ExpressionParser:
    def __init__(self):
        self.tokens = []
        self.pos = 0
        self.max_depth = 10

    def parse(self, expression):
        self.tokens = self._tokenize(expression)
        self.pos = 0

        if not self.tokens:
            raise ValueError("Пустое выражение")

        self._check_depth(expression)
        result = self._parse_expression()

        if self.pos < len(self.tokens):
            raise ValueError(f"Неожиданный токен: {self.tokens[self.pos]}")

        return ExpressionTree(result)

    def _tokenize(self, expression):
        tokens = []
        i = 0
        n = len(expression)

        while i < n:
            ch = expression[i]

            if ch.isspace():
                i += 1
                continue

            if ch.isdigit():
                num = ''
                while i < n and expression[i].isdigit():
                    num += expression[i]
                    i += 1
                tokens.append(num)
                continue

            if ch.isalpha():
                tokens.append(ch)
                i += 1
                continue

            if ch in '+-*/()':
                tokens.append(ch)
                i += 1
                continue

            raise ValueError(f"Недопустимый символ: '{ch}'")

        return tokens

    def _check_depth(self, expression):
        max_depth = 0
        current_depth = 0

        for ch in expression:
            if ch == '(':
                current_depth += 1
                max_depth = max(max_depth, current_depth)
            elif ch == ')':
                current_depth -= 1
                if current_depth < 0:
                    raise ValueError("Несбалансированные скобки")

        if current_depth != 0:
            raise ValueError("Несбалансированные скобки")

        if max_depth > self.max_depth:
            raise ValueError(f"Превышена глубина вложенности ({self.max_depth})")

    def _parse_expression(self):
        return self._parse_add_sub()

    def _parse_add_sub(self):
        left = self._parse_mul_div()

        while self.pos < len(self.tokens) and self.tokens[self.pos] in '+-':
            op = self.tokens[self.pos]
            self.pos += 1
            right = self._parse_mul_div()
            left = BinaryOperationNode(left, op, right)

        return left

    def _parse_mul_div(self):
        left = self._parse_unary()

        while self.pos < len(self.tokens) and self.tokens[self.pos] in '*/':
            op = self.tokens[self.pos]
            self.pos += 1
            right = self._parse_unary()
            left = BinaryOperationNode(left, op, right)

        return left

    def _parse_unary(self):
        if self.pos < len(self.tokens) and self.tokens[self.pos] == '-':
            self.pos += 1
            child = self._parse_unary()
            return UnaryOperationNode('-', child)

        return self._parse_primary()

    def _parse_primary(self):
        if self.pos >= len(self.tokens):
            raise ValueError("Неожиданный конец выражения")

        token = self.tokens[self.pos]

        if token.isdigit():
            self.pos += 1
            return NumberNode(int(token))

        if token.isalpha() and len(token) == 1:
            self.pos += 1
            return VariableNode(token)

        if token == '(':
            self.pos += 1
            node = self._parse_expression()

            if self.pos >= len(self.tokens) or self.tokens[self.pos] != ')':
                raise ValueError("Ожидалась закрывающая скобка")

            self.pos += 1
            return node

        raise ValueError(f"Неожиданный токен: '{token}'")


def parse_expression(expression, max_depth=10):
    parser = ExpressionParser()
    parser.max_depth = max_depth
    return parser.parse(expression)


#  MAIN

import sys


def main():
    print("=" * 60)
    print("ПОСТРОЕНИЕ И УПРОЩЕНИЕ ДЕРЕВА ВЫРАЖЕНИЙ")
    print("=" * 60)
    print("Операции: +, -, *, /")
    print("Переменные: a, b, c, ...")
    print("=" * 60)

    while True:
        print("\nМЕНЮ:")
        print("  1. Ввести выражение")
        print("  2. Примеры")
        print("  3. Выход")
        print("-" * 60)

        choice = input("Выберите пункт (1-3): ").strip()

        if choice == '1':
            try:
                expr = input("Введите выражение: ").strip()
                if not expr:
                    print("Ошибка: пустое выражение")
                    continue

                tree = parse_expression(expr)
                print(f"\nИсходное: {tree}")

                simplified = tree.simplify()
                print(f"Упрощено: {simplified}")

                vars_found = set()
                for ch in str(tree):
                    if ch.isalpha():
                        vars_found.add(ch)

                if vars_found:
                    print(f"\nПеременные: {', '.join(sorted(vars_found))}")
                    values = {}
                    for var in sorted(vars_found):
                        while True:
                            try:
                                val = input(f"  {var} = ")
                                if '.' in val:
                                    values[var] = float(val)
                                else:
                                    values[var] = int(val)
                                break
                            except ValueError:
                                print("  Введите число!")

                    result = tree.evaluate(values)
                    print(f"\nРезультат: {result}")
                else:
                    result = tree.evaluate({})
                    print(f"\nРезультат: {result}")

            except Exception as e:
                print(f"Ошибка: {e}")

        elif choice == '2':
            examples = [
                ("a*b+a*c", "a*b + a*c -> a*(b+c)"),
                ("a*b-a*c", "a*b - a*c -> a*(b-c)"),
                ("a*c+b*c", "a*c + b*c -> (a+b)*c"),
                ("a*c-b*c", "a*c - b*c -> (a-b)*c"),
                ("2*x+3*y", "С числами"),
                ("(a+b)*(c-d)", "Со скобками"),
                ("a+0", "a + 0 -> a"),
                ("a*1", "a * 1 -> a"),
                ("a*0", "a * 0 -> 0"),
                ("a-a", "a - a -> 0"),
                ("a/a", "a / a -> 1"),
            ]

            print("\nПРИМЕРЫ:")
            for i, (expr, desc) in enumerate(examples, 1):
                print(f"  {i}. {expr:15} - {desc}")

            try:
                choice2 = input("\nВыберите пример (1-11): ").strip()
                if not choice2:
                    continue

                idx = int(choice2)
                if 1 <= idx <= len(examples):
                    expr = examples[idx - 1][0]
                    print(f"\nВыражение: {expr}")

                    tree = parse_expression(expr)
                    print(f"Дерево:   {tree}")

                    simplified = tree.simplify()
                    print(f"Упрощено: {simplified}")

                    if str(tree) != str(simplified):
                        print(" Упрощение выполнено!")
                    else:
                        print(" Не упростилось")
                else:
                    print("Неверный номер")

            except ValueError:
                print("Ошибка: введите число")
            except Exception as e:
                print(f"Ошибка: {e}")

        elif choice == '3':
            print("\nДо свидания!")
            sys.exit(0)

        else:
            print("Неверный выбор")

        input("\nНажмите Enter...")


if __name__ == "__main__":
    main()
