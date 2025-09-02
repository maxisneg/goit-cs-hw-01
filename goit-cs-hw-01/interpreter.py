

# Типы токенов
INTEGER, PLUS, MINUS, MUL, DIV, LPAREN, RPAREN, EOF = (
    'INTEGER', 'PLUS', 'MINUS', 'MUL', 'DIV', 'LPAREN', 'RPAREN', 'EOF'
)

class Token:
    """Класс для представления токена"""
    def __init__(self, type, value):
        self.type = type
        self.value = value

    def __str__(self):
        return f'Token({self.type}, {repr(self.value)})'

class Lexer:
    """Лексер, который разбивает входную строку на токены"""
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.current_char = self.text[self.pos]

    def advance(self):
        """Перемещает 'указатель' на следующий символ"""
        self.pos += 1
        if self.pos > len(self.text) - 1:
            self.current_char = None 
        else:
            self.current_char = self.text[self.pos]

    def skip_whitespace(self):
        """Пропускает пробелы"""
        while self.current_char is not None and self.current_char.isspace():
            self.advance()

    def integer(self):
        """Возвращает целое число, собранное из последовательности цифр"""
        result = ''
        while self.current_char is not None and self.current_char.isdigit():
            result += self.current_char
            self.advance()
        return int(result)

    def get_next_token(self):
        """Основной метод лексера"""
        while self.current_char is not None:
            if self.current_char.isspace():
                self.skip_whitespace()
                continue
            if self.current_char.isdigit():
                return Token(INTEGER, self.integer())
            if self.current_char == '+':
                self.advance()
                return Token(PLUS, '+')
            if self.current_char == '-':
                self.advance()
                return Token(MINUS, '-')        
            if self.current_char == '*':
                self.advance()
                return Token(MUL, '*')
            if self.current_char == '/':
                self.advance()
                return Token(DIV, '/')
            if self.current_char == '(':
                self.advance()
                return Token(LPAREN, '(')
            if self.current_char == ')':
                self.advance()
                return Token(RPAREN, ')')
            
            raise Exception('Ошибка синтаксического анализа')
            
        return Token(EOF, None)



class AST:
    """Базовый класс для всех узлов AST (Абстрактное синтаксическое дерево)"""
    pass

class BinOp(AST):
    """Узел для бинарных операций (напр., 2 + 3)"""
    def __init__(self, left, op, right):
        self.left = left
        self.token = self.op = op
        self.right = right

class Num(AST):
    """Узел для чисел"""
    def __init__(self, token):
        self.token = token
        self.value = token.value

class Parser:
    """Парсер, который строит AST из токенов"""
    def __init__(self, lexer):
        self.lexer = lexer
        self.current_token = self.lexer.get_next_token()

    def eat(self, token_type):
        """'Съедает' текущий токен, если он соответствует ожидаемому"""
        if self.current_token.type == token_type:
            self.current_token = self.lexer.get_next_token()
        else:
            raise Exception('Ошибка синтаксического анализа: неверный токен')

    def factor(self):
        """Обрабатывает числа и выражения в скобках (высший приоритет)"""
        token = self.current_token
        if token.type == INTEGER:
            self.eat(INTEGER)
            return Num(token)
        elif token.type == LPAREN:
            self.eat(LPAREN)
            node = self.expr()
            self.eat(RPAREN)
            return node

    def term(self):
        """Обрабатывает умножение и деление (средний приоритет)"""
        node = self.factor()
        while self.current_token.type in (MUL, DIV):
            token = self.current_token
            if token.type == MUL:
                self.eat(MUL)
            elif token.type == DIV:
                self.eat(DIV)
            node = BinOp(left=node, op=token, right=self.factor())
        return node

    def expr(self):
        """Обрабатывает сложение и вычитание (низший приоритет)"""
        node = self.term()
        while self.current_token.type in (PLUS, MINUS):
            token = self.current_token
            if token.type == PLUS:
                self.eat(PLUS)
            elif token.type == MINUS:
                self.eat(MINUS)
            node = BinOp(left=node, op=token, right=self.term())
        return node
    
    def parse(self):
        return self.expr()


class Interpreter:
    """Интерпретатор, который обходит AST и вычисляет результат"""
    def __init__(self, parser):
        self.parser = parser

    def visit_BinOp(self, node):
        """Посещение узла бинарной операции"""
        if node.op.type == PLUS:
            return self.visit(node.left) + self.visit(node.right)
        elif node.op.type == MINUS:
            return self.visit(node.left) - self.visit(node.right)
        
        elif node.op.type == MUL:
            return self.visit(node.left) * self.visit(node.right)
        elif node.op.type == DIV:
            
            right_val = self.visit(node.right)
            if right_val == 0:
                raise ZeroDivisionError("Ошибка: деление на ноль")
            return self.visit(node.left) / right_val

    def visit_Num(self, node):
        """Посещение узла числа"""
        return node.value

    def interpret(self):
        """Основной метод интерпретатора"""
        tree = self.parser.parse()
        if tree is None:
            return ''
        return self.visit(tree)
    
    def visit(self, node):
        """Общий метод посещения узлов"""
        method_name = 'visit_' + type(node).__name__
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        raise Exception(f'Нет метода visit_{type(node).__name__}')



def main():
    """Основная функция для запуска калькулятора"""
    print("Простой калькулятор. Введите 'exit' для выхода.")
    while True:
        try:
            text = input('calc> ')
            if text.lower() == 'exit':
                break
        except (EOFError, KeyboardInterrupt):
            break
        if not text:
            continue
        try:
            lexer = Lexer(text)
            parser = Parser(lexer)
            interpreter = Interpreter(parser)
            result = interpreter.interpret()
            print(result)
        except Exception as e:
            print(e)

if __name__ == '__main__':
    main()