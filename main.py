class CoffeeOrder:
    def __init__(
        self,
        base: str,
        size: str,
        milk: str = 'none',
        syrups: tuple = (),
        sugar: int = 0,
        iced: bool = False,
        price: float = 0.0,
        description: str = ''
    ) -> None:
        self.base = base
        self.size = size
        self.milk = milk
        self.syrups = syrups
        self.sugar = sugar
        self.iced = iced
        self.price = price
        self.description = description

    def __str__(self) -> str:
        if not self.description:
            return f'Total: {round(self.price, 2)}'
        return self.description


class CoffeeOrderBuilder:
    '''
    Строитель заказа кофе с валидацией и расчетом цены.
    
    Правила:
    - Обязательные поля: base и size
    - Допустимые значения base: ['espresso', 'americano', 'latte', 'cappuccino']
    - Допустимые значения size: ['small', 'medium', 'large']
    - Допустимые значения milk: ['none', 'whole', 'skim', 'oat', 'soy']
    - Максимум 4 сиропа, дубликаты игнорируются
    - Сахар: 0-5
    '''
    BASE_PRICE = {
        'espresso': 200,
        'americano': 250,
        'latte': 300,
        'cappuccino': 320
    }  
    SIZE_MULT = {
        'small': 1.0,
        'medium': 1.2,
        'large': 1.4
    }
    MILK_PRICE = {
        'none': 0,
        'whole': 30,
        'skim': 30,
        'oat': 60,
        'soy': 50
    }
    SUGAR_LIMITS = {
        'min': 0,
        'max': 5
    }
    MAX_SYRUPS = 4
    SYRUP_PRICE = 40
    ICE_PRICE = 0.2

    def __init__(self) -> None:
        '''Инициализация состояния строителя.'''
        self._base: str = ''
        self._size: str = ''
        self._milk: str = 'none'
        self._syrups: set = set()
        self._sugar: int = 0
        self._iced: bool = False
        self._price: float = 0
        self._description: str = ''
    
    def set_base(self, base: str) -> 'CoffeeOrderBuilder':
        '''Устанавливает тип кофе.
        
        Принимает строку.
        '''
        if base not in self.BASE_PRICE:
            raise ValueError(f'Invalid type of base')
        self._base = base
        return self
    
    def set_size(self, size: str) -> 'CoffeeOrderBuilder':
        '''Устанавливает размер кофе.
        
        Принимает строку.
        '''
        if size not in self.SIZE_MULT:
            raise ValueError(f'Invalid type of size')
        self._size = size
        return self

    def set_milk(self, milk: str) -> 'CoffeeOrderBuilder':
        '''Устанавливает тип молока.
        
        Принимает строку.
        '''
        if milk not in self.MILK_PRICE:
            raise ValueError(f'Invalid type of milk')
        self._milk = milk
        return self
    
    def add_syrup(self, name: str) -> 'CoffeeOrderBuilder':
        '''Добавляет сироп.
        
        Принимает строку.
        '''
        self._syrups.add(name)
        if len(self._syrups) > self.MAX_SYRUPS:
            self._syrups.remove(name)
            raise ValueError('Maximum amount of syrups')
        return self
    
    def set_sugar(self, teaspoons: int) -> 'CoffeeOrderBuilder':
        '''Устанавливает количество сахара.
        
        Принимает целое число.
        '''
        if teaspoons < self.SUGAR_LIMITS['min']:
            raise ValueError('The amount of sugar cannot be less than 0')
        if teaspoons > self.SUGAR_LIMITS['max']:
            raise ValueError('The amount of sugar is above limit')
        self._sugar = teaspoons
        return self

    def set_iced(self, iced: bool = True) -> 'CoffeeOrderBuilder':
        '''Устанавливает нужен ли лед.
        
        Принимает булево значение.
        '''
        self._iced = iced
        return self
    
    def clear_extras(self) -> 'CoffeeOrderBuilder':
        '''Сбрасывает все добавки (молоко, сиропы, сахар, лед).'''
        self._syrups.clear()
        return self \
            .set_milk('none') \
            .set_sugar(0) \
            .set_iced(False)
    
    def build(self) -> 'CoffeeOrder':
        '''Создает объект заказа кофе.'''
        if not self._base:
            raise ValueError('Missing base')
        if not self._size:
            raise ValueError('Missing size')
        description = self._make_description()
        price = self._count_total_price()
        return CoffeeOrder(
            base=self._base,
            size=self._size,
            milk=self._milk,
            syrups=tuple(self._syrups),
            sugar=self._sugar,
            iced=self._iced,
            description=description,
            price=price
        )

    def _count_total_price(self) -> float:
        '''Считает цену заказа.'''
        base_price = self.BASE_PRICE[self._base]
        size_mult = self.SIZE_MULT[self._size]
        milk_fee = self.MILK_PRICE[self._milk]
        syrups_fee = self.SYRUP_PRICE * len(self._syrups)
        ice_price = self.ICE_PRICE if self._iced else 0.0
        price = base_price * size_mult + milk_fee + syrups_fee + ice_price
        return price
    
    def _make_description(self) -> str:
        '''Создает описание заказа.'''
        parts = []
        
        if self._base:
            parts.append(f'<{self._base}>')
        if self._size:
            parts.append(f'<{self._size}>')
        if self._milk != 'none':
            parts.append(f'[with {self._milk} milk]')
        if len(self._syrups) > 0:
            parts.append(f'[+{' +'.join(sorted(self._syrups))}]')
        if self._iced:
            parts.append('[(iced)]')
        if self._sugar > 0:
            parts.append(f'[<{self._sugar}> tsp sugar]')

        return ' '.join(parts)


def test_base_order():
    builder = CoffeeOrderBuilder()
    order1 = builder.set_base('espresso') \
        .set_size('small') \
        .set_milk('soy') \
        .add_syrup('hazelnut') \
        .add_syrup('vanilla') \
        .set_sugar(1) \
        .set_iced() \
        .build()
    order2 = builder.set_size('large') \
        .clear_extras() \
        .add_syrup('chocolate') \
        .set_sugar(3) \
        .build()
    
    assert order1.base == order2.base == 'espresso'
    assert order1.size == 'small'
    assert order2.size == 'large'
    assert order1.milk == 'soy'
    assert order2.milk == 'none'
    assert 'hazelnut' in order1.syrups
    assert 'vanilla' in order1.syrups
    assert 'chocolate' not in order1.syrups
    assert 'chocolate' in order2.syrups
    assert 'hazelnut' not in order2.syrups
    assert 'vanilla' not in order2.syrups
    assert order1.sugar == 1
    assert order2.sugar == 3
    assert order1.iced
    assert not order2.iced
    assert order1.price == 330.2
    assert order2.price == 320.0
    print(order1)
    assert str(order1) == '<espresso> <small> [with soy milk] [+hazelnut +vanilla] [(iced)] [<1> tsp sugar]'
    print(order2)
    assert str(order2) == '<espresso> <large> [+chocolate] [<3> tsp sugar]'
    
    order1.description = ''
    assert str(order1) == 'Total: 330.2'

    print('base test passed')


def test_default_options():
    builder = CoffeeOrderBuilder()
    order = builder.set_base('latte').set_size('medium').build()
    
    assert order.milk == 'none'
    assert len(order.syrups) == 0
    assert order.sugar == 0
    assert order.iced == False
    assert order.price == 360.0
    assert str(order) == '<latte> <medium>'
    print('default options test passed')


def test_limits():
    builder = CoffeeOrderBuilder()
    errors = []
    
    try:
        builder.build()
    except ValueError as e:
        assert str(e) == 'Missing base'
        errors.append(str(e))
        
    try:
        builder.set_base('matcha')
    except ValueError as e:
        assert str(e) == 'Invalid type of base'
        errors.append(str(e))

    try:
        builder.set_base('cappuccino').build()
    except ValueError as e:
        assert str(e) == 'Missing size'
        errors.append(str(e))
    
    try:
        builder.set_size('any')
    except ValueError as e:
        assert str(e) == 'Invalid type of size'
        errors.append(str(e))

    builder.set_size('large')

    try:
        builder.set_milk('almond')
    except ValueError as e:
        assert str(e) == 'Invalid type of milk'
        errors.append(str(e))

    try:
        builder.set_sugar(-1)
    except ValueError as e:
        assert str(e) == 'The amount of sugar cannot be less than 0'
        errors.append(str(e))

    try:
        builder.set_sugar(6)
    except ValueError as e:
        assert str(e) == 'The amount of sugar is above limit'
        errors.append(str(e))
    
    try:
        builder.add_syrup('s1').add_syrup('s2').add_syrup('s3').add_syrup('s4').add_syrup('s5')
    except ValueError as e:
        assert str(e) == 'Maximum amount of syrups'
        errors.append(str(e))

    try:
        builder.add_syrup('s1').build()
    except ValueError:
        raise Exception('Syrup duplicate should not increase number of syrups or the price')

    assert 'Missing base' in errors
    assert 'Invalid type of base' in errors
    assert 'Missing size' in errors
    assert 'Invalid type of size' in errors
    assert 'Invalid type of milk' in errors
    assert 'The amount of sugar cannot be less than 0' in errors
    assert 'The amount of sugar is above limit' in errors
    assert 'Maximum amount of syrups' in errors
    print('limits test passed')
    

test_base_order()
test_default_options()
test_limits()
