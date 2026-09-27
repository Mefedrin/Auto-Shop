import random
from django.db import models
from django.contrib.auth.models import User

# Реальные диапазоны годов выпуска моделей
CAR_PRODUCTION_YEARS = {
    # ВАЗ / LADA
    '2107': (1982, 2012),
    '2110': (1995, 2007),
    '2114': (2001, 2013),
    'Granta': (2011, 2024),
    'Vesta': (2015, 2024),
    'Priora': (2007, 2018),
    'Largus': (2012, 2024),
    'Niva': (1977, 2024),

    # Toyota
    'Camry': (1982, 2024),
    'Corolla': (1966, 2024),
    'RAV4': (1994, 2024),
    'Land Cruiser': (1990, 2024),

    # Hyundai / Kia
    'Solaris': (2010, 2024),
    'Creta': (2016, 2024),
    'Tucson': (2004, 2024),
    'Rio': (2000, 2024),
    'Ceed': (2006, 2024),
    'Sportage': (1993, 2024),

    # VAG
    'Polo': (1975, 2024),
    'Passat': (1973, 2023),
    'Tiguan': (2007, 2024),
    'Octavia': (1996, 2024),
    'Rapid': (2012, 2024),

    # Renault
    'Logan': (2004, 2022),
    'Sandero': (2007, 2022),
    'Duster': (2010, 2024),

    # BMW / Mercedes
    '3 Series': (1975, 2024),
    '5 Series': (1972, 2024),
    'X5': (1999, 2024),
    'C-Class': (1993, 2024),
    'E-Class': (1984, 2024),
}

class CarBrand(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Марка")

    class Meta:
        verbose_name = "Марка авто"
        verbose_name_plural = "Марки авто"

    def __str__(self):
        return self.name

class CarModel(models.Model):
    brand = models.ForeignKey(CarBrand, on_delete=models.CASCADE, related_name='models', verbose_name="Марка")
    name = models.CharField(max_length=100, verbose_name="Модель")

    class Meta:
        verbose_name = "Модель авто"
        verbose_name_plural = "Модели авто"

    def __str__(self):
        return f"{self.brand.name} {self.name}"

class CarVehicle(models.Model):
    vin = models.CharField(max_length=17, unique=True, verbose_name="VIN-код")
    car_model = models.ForeignKey(CarModel, on_delete=models.CASCADE, related_name='vehicles', verbose_name="Модель авто", null=True, blank=True)
    brand = models.CharField(max_length=50, verbose_name="Марка")
    model_name = models.CharField(max_length=50, verbose_name="Модель")
    generation = models.CharField(max_length=60, verbose_name="Поколение")
    year = models.PositiveIntegerField(default=2020, verbose_name="Год выпуска")
    factory_color = models.CharField(max_length=60, verbose_name="Заводской цвет кузова")

    class Meta:
        verbose_name = "Автомобиль (VIN)"
        verbose_name_plural = "Автомобили (VIN)"
        db_table = 'Автомобили'
        managed = False

    def __str__(self):
        return f"{self.brand} {self.model_name} ({self.vin})"

class FactoryColor(models.Model):
    name = models.CharField(max_length=50, verbose_name="Заводской цвет")
    code = models.CharField(max_length=20, unique=True, verbose_name="Код краски")

    class Meta:
        verbose_name = "Заводской цвет"
        verbose_name_plural = "Заводские цвета"

    def __str__(self):
        return f"{self.name} ({self.code})"

class PartCategory(models.Model):
    name = models.CharField(max_length=100, verbose_name="Категория запчасти")
    is_body_part = models.BooleanField(default=False, verbose_name="Это кузовная деталь?")

    class Meta:
        verbose_name = "Категория запчастей"
        verbose_name_plural = "Категории запчастей"

    def __str__(self):
        return self.name

class Part(models.Model):
    id = models.AutoField(primary_key=True, db_column='id')
    title = models.CharField(max_length=200, verbose_name="Название детали", db_column='name')
    car_brand = models.CharField(max_length=50, verbose_name="Марка авто", db_column='car_brand')
    car_model = models.CharField(max_length=50, verbose_name="Модель авто", db_column='car_model')
    brand = models.CharField(max_length=100, verbose_name="Бренд детали", db_column='brand')
    category = models.ForeignKey(PartCategory, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Категория")
    year = models.PositiveIntegerField(default=2020, verbose_name="Год", db_column='year')
    colors = models.ManyToManyField(FactoryColor, blank=True, verbose_name="Доступные заводские цвета")
    analogues = models.CharField(max_length=250, blank=True, verbose_name="Аналоги", db_column='analogues')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена", db_column='price')
    quantity = models.PositiveIntegerField(default=10, verbose_name="Остаток", db_column='quantity')
    card_discount = models.PositiveIntegerField(default=0, verbose_name="Скидка", db_column='card_discount')

    class Meta:
        verbose_name = "Деталь"
        verbose_name_plural = "Детали"
        db_table = 'Склад'
        managed = False

    def save(self, *args, **kwargs):
        # Если год не задан или стоит дефолтный — рандомим строго в реальном диапазоне выпуска модели
        if not self.year or self.year == 2020:
            yr_range = CAR_PRODUCTION_YEARS.get(str(self.car_model).strip(), (2010, 2022))
            self.year = random.randint(yr_range[0], yr_range[1])
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} — {self.car_brand} {self.car_model} ({self.year})"

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Пользователь")
    customer_name = models.CharField(max_length=150, verbose_name="Имя клиента", db_column='customer_name')
    phone = models.CharField(max_length=30, verbose_name="Телефон", db_column='phone')
    items_summary = models.TextField(verbose_name="Содержимое заказа", db_column='items_summary')
    total_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Итоговая сумма (руб.)", db_column='total_price')
    payment_bank = models.CharField(max_length=80, verbose_name="Способ оплаты / Банк", db_column='payment_bank')
    delivery_date = models.DateField(verbose_name="Дата выдачи", db_column='delivery_date')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата оформления", db_column='created_at')

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        db_table = 'Заказы'
        managed = False

    def __str__(self):
        return f"Заказ #{self.id} — {self.customer_name}"