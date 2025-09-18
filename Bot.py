#Блок подготовки
import telebot
from telebot import types
from telebot.types import LabeledPrice, ShippingOption
import pymysql
import PIL
from PIL import Image, ImageDraw, ImageFont
import textwrap
import requests
import json
from typing import Optional
connection=pymysql.connect(host='127.0.0.1',user='root',password='14235',database='Information') #Подключение к БД
mybot=telebot.TeleBot('8245977570:AAFeaMI4dGrBmp8_ClluSvyAy-udjx9e66Q') #Подключение к боту
LM_STUDIO_URL = "http://127.0.0.1:1234/v1/chat/completions"  # Стандартный порт LM Studio
data={}#Создаю словарь, чтобы данные пользователей не смешивались

def con (query1): #Фукция соединения с БД и получением результата
    connection=pymysql.connect(host='127.0.0.1',user='root',password='14235',database='Information') #Подключение к БД    sqlcursor=connection.cursor()
    sqlcursor=connection.cursor()
    query="{!s}".format(query1)
    sqlcursor.execute(query)
    connection.commit()
    result=sqlcursor.fetchone()
    connection.close()
    return result

def con_to_insert(query2): #Функция соединения с БД без получения результата
    connection=pymysql.connect(host='127.0.0.1',user='root',password='14235',database='Information') #Подключение к БД    sqlcursor=connection.cursor()
    sqlcursor=connection.cursor()
    query="{!s}".format(query2)
    sqlcursor.execute(query)
    connection.commit()
    connection.close()

def stroki (stroka): #Функция убирает первые два и последние три символа из данных типа str (Из БД текст извлекается с этими лишними символами)
    result_stroka1=''
    result_stroka2=''
    a=len(stroka)-2
    for i in range(a):
        result_stroka1=result_stroka1+stroka[i+2]
    for j in range(len(result_stroka1)-3):
        result_stroka2=result_stroka2+result_stroka1[j]
    return result_stroka2

def stroki_for_number (stroka): #Функция убирает первый и последние два символа из данных типа str
    result_stroka1=''
    result_stroka2=''
    a=len(stroka)-1
    for i in range(a):
        result_stroka1=result_stroka1+stroka[i+1]
    for j in range(len(result_stroka1)-2):
        result_stroka2=result_stroka2+result_stroka1[j]
    return result_stroka2

def get_data_title(x): #Функция извлекает из БД заголовок
    query="select Title from Banner where ID={!s}".format(x)
    result=str(con(query))
    title=stroki(result)
    return title

def get_data_description(x): #Функция извлекает из БД описание
    query="select Product_Description from Banner where ID={!s}".format(x)
    result=str(con(query))
    description=stroki(result)
    return description

def get_data_thumb_url(x): #Функция извлекает из БД url-адресс
    query="select thumb_url from Banner where ID={!s}".format(x)
    result=str(con(query))
    thumb_url=stroki(result)
    return thumb_url

def get_data_message(x): #Функция извлекает из БД сообщение пользователя
    query="select message from Banner where ID={!s}".format(x)
    result=str(con(query))
    message=stroki(result)
    return message

def get_data_photo(x): #Функция извлекает из БД фото
    query="select Photo from Banner where Message='{!s}'".format(x)
    result=str(con(query))
    photo=stroki(result)
    return photo

def get_data_label(x): #Функция извлекает из БД название
    query="select label from Banner where ID={!s}".format(x)
    result=str(con(query))
    label=stroki(result)
    return label

def get_data_amount(x): #Функция извлекает из БД цену
    query="select amount from Banner where ID={!s}".format(x)
    result=str(con(query))
    amount=int(stroki_for_number(result))
    return amount

def get_data_description_when_buy(x): #Функция извлекает из БД описание товара перед покупкой
    query="select Product_Description_when_buy from Banner where ID={!s}".format(x)
    result=str(con(query))
    description_when_buy=stroki(result)
    return description_when_buy

def get_number_of_lines():
    query="select count(1) from Banner" #Узнаём, сколько строк с товаром в БД
    result=str(con(query))
    number_of_lines=int(stroki_for_number(result))
    return number_of_lines


# Хранилище для истории диалогов (в реальном проекте используйте БД)
#user_sessions = {}
@mybot.message_handler(commands=['start']) #Команда start, начало работы
def when_start(message):
    switch_keyboard=types.InlineKeyboardMarkup()
    key=types.InlineKeyboardButton(text="Баннер", switch_inline_query_current_chat="Баннер")
    switch_keyboard.add(key)
    mybot.send_message(message.chat.id, 'Что хотите сделать?',reply_markup=switch_keyboard)
    
@mybot.message_handler(commands=['help']) #Команда help, помощь с командами
def help(message):
    mybot.send_message(message.chat.id, 'Вы можете написать /start или /help, а также воспользоваться кнопками с клавиатуры. Чтобы сделать заказ, выберите ресторан и нажмите "Меню ресторана".')

#Блок работы с текстовыми сообщениями
@mybot.message_handler(content_types=['text'])
def answer_message(message):
    if message.text=='Выбор символов': #Убирание старой клавиатуры, добавление новой
        switch_keyboard=types.InlineKeyboardMarkup()
        key=types.InlineKeyboardButton(text="Символы", switch_inline_query_current_chat="Меню")
        switch_keyboard.add(key)
        mybot.send_message(message.chat.id, 'Что хотите добавить (1 продукт)?',reply_markup=switch_keyboard)
    
    elif message.text=='oY>@W39-cQuyKvY}3>yimdN4GTYdgg': #Переход в режим администратора
        telegram_id=message.from_user.id #Узнаю ID пользователя
        query="select * from Adm where TelegramID='%s'" % telegram_id
        result=con(query) #Получаю информацию есть ли уже такой пользователь
        if result!=None:
            mybot.send_message(message.chat.id,'Вы уже в находитесь в режиме администратора или рабочего. Чтобы зайти в режим администратора, нужно выйти из других режимов. Чтобы сделать это напишите Выйти.')
        else:
            query="insert into Adm values({:d})".format(telegram_id)
            con_to_insert(query)
            keyboard=types.ReplyKeyboardMarkup(resize_keyboard=True)
            button1=types.KeyboardButton('Добавить новую позицию в меню ➕')
            button2=types.KeyboardButton('Удалить позицию в меню 🗑')
            button3=types.KeyboardButton('Изменить позицию в меню ⚙️')
            button4=types.KeyboardButton('Выйти')
            keyboard.add(button1)
            keyboard.add(button2)
            keyboard.add(button3)
            keyboard.add(button4)
            mybot.send_message(message.chat.id,'Вы можете выбрать любую функцию по кнопкам ниже',reply_markup=keyboard)
    elif message.text=='Добавить новую позицию в меню ➕':
        telegram_id=message.from_user.id
        query="select * from Adm where TelegramID='%s'" % telegram_id
        result1=str(con(query))
        result=stroki(result1)
        if result!=None:
            mybot.send_message(message.chat.id, 'Напишите ID позиции (не должен совпадать с уже существующими)')
            mybot.register_next_step_handler(message,product_id) #Переход к следующей функции

    elif message.text=='Поделиться 🌐':
        markup = types.InlineKeyboardMarkup()
        switch_button = types.InlineKeyboardButton(text='Эта кнопка', switch_inline_query="Добро пожаловать!")
        markup.add(switch_button)
        mybot.send_message(message.chat.id, "Нажмите на кнопку, чтобы поделиться ботом с другом", reply_markup = markup)

    elif message.text=='Удалить позицию в меню 🗑':
        telegram_id=message.from_user.id
        query="select * from Adm where TelegramID='%s'" % telegram_id
        result1=str(con(query))
        result=stroki(result1)
        if result!=None:
            mybot.send_message(message.chat.id, 'Напишите название позиции, которую хотите удалить:')
            mybot.register_next_step_handler(message,product_delete) #Переход к следующей функции

    elif message.text=='Изменить позицию в меню ⚙️':
        telegram_id=message.from_user.id
        query="select * from Adm where TelegramID='%s'" % telegram_id
        result1=str(con(query))
        result=stroki(result1)
        if result!=None:
            mybot.send_message(message.chat.id, 'Напишите название позиции, которую хотите изменить:')
            mybot.register_next_step_handler(message,product_update1) #Переход к следующей функции

    elif message.text=='Выйти': #Выход из всех режимов
        mybot.send_message(message.chat.id,'Вы вышли из всех режимов.')
        telegram_id=message.from_user.id
        keyboard=types.ReplyKeyboardMarkup(resize_keyboard=True)
        query="delete from Adm where TelegramID<='%s'" % telegram_id
        con_to_insert(query)
        mybot.send_message(message.chat.id,'Здравствуйте! Рады, что вы выбрали наш ресторан! Надеемся, вам всё понравится!\nЧто будем делать?',reply_markup=keyboard)
    else:
        o=0
        number_of_lines=get_number_of_lines()
        for l in range(1, number_of_lines+1):
            if message.text=='{!s}'.format(get_data_message(l)):
                mybot.send_message(message.chat.id, "Введите заглавие:")
                mybot.register_next_step_handler(message, banner_title)
                o=1
                global data
                data[message.chat.id]=get_data_message(l)
        if o==0:
            try:
                response = requests.post(
                LM_STUDIO_URL,
                json={"model": "local-model",  # Добавляем обязательное поле model
                        "messages": [{"role": "user", "content": message.text}],
                        "temperature": 0.7,
                        "max_tokens": -1,
                        "stream": False},
                        headers={"Content-Type": "application/json"},
                        timeout=30)
        
        # Дебаггинг: выводим ответ от LM Studio
                print(f"Status: {response.status_code}")
                print(f"Response: {response.text}")
    
                if response.status_code == 200:
                    data = response.json()
                # Проверяем наличие всех необходимых полей в ответе
                    if "choices" in data and len(data["choices"]) > 0:
                        if "message" in data["choices"][0] and "content" in data["choices"][0]["message"]:
                            answer = data["choices"][0]["message"]["content"]
                            mybot.reply_to(message, answer)
                        else:
                            mybot.reply_to(message, "Некорректный формат ответа от модели")
                    else:
                        mybot.reply_to(message, "Модель не вернула ответ")
                else:
                    mybot.reply_to(message, f"Ошибка сервера: {response.status_code}")
            
            except requests.exceptions.ConnectionError:
                mybot.reply_to(message, "Не удалось подключиться к LM Studio. Убедитесь, что сервер запущен.")
            except requests.exceptions.Timeout:
                mybot.reply_to(message, "Таймаут соединения с LM Studio")
            except Exception as e:
                mybot.reply_to(message, f"Произошла ошибка: {str(e)}")
    
def banner_title(message):
    telegram_id=message.from_user.id
    text_img=message.text
    path=get_data_photo(data[message.chat.id])
    img = Image.open(path)
    logo = Image.open('logo.png')
    logo_new=logo.resize((389, 389), PIL.Image.Resampling.NEAREST)
    #img.paste(logo_new, (89, 89), mask=logo_new)
    font =ImageFont.truetype("gteestiprodisplay_regular.otf", size=89)
    idraw = ImageDraw.Draw(img)
    len_img=textwrap.wrap(text_img, width=30)
    text_img=textwrap.fill(text_img, width=30)
    #idraw.text((389+89+89, 389+89+89), f'{text_img}', font=font, fill="black")
    idraw.text((89+89, 89+89), f'{text_img}', font=font, fill="black")
    img.save('test_text.png')
    img = Image.open('test_text.png')
    data[message.chat.id]=len(len_img)
    mybot.send_message(message.chat.id, "Введите текст:")
    mybot.register_next_step_handler(message, banner_text)

def banner_text(message):
    telegram_id=message.from_user.id
    text_img=textwrap.fill(message.text, width=34)
    len_img=data[message.chat.id]
    img = Image.open("test_text.png")
    font =ImageFont.truetype("gteestiprodisplay_regular.otf", size=72)
    idraw = ImageDraw.Draw(img)
    #idraw.text((389+89+89, 389+89+89+89*len_img), f'{text_img}', font=font, fill="black")
    idraw.text((89+89, 89+89+89*len_img), f'{text_img}', font=font, fill="black")
    img.save('test_text.png')
    img = Image.open('test_text.png')
    img.save('test_text_pro.png')
    mybot.send_photo(message.chat.id, img)
    switch_keyboard=types.InlineKeyboardMarkup()
    key=types.InlineKeyboardButton(text="Баннер", switch_inline_query_current_chat="Баннер")
    switch_keyboard.add(key)
    mybot.send_message(message.chat.id, 'Что хотите сделать?',reply_markup=switch_keyboard)
    
    
def product_update1(message):
    telegram_id=message.from_user.id
    data['product_title_to_update'+str(telegram_id)]=message.text
    mybot.send_message(message.chat.id, 'Напишите что хотите изменить:')
    mybot.register_next_step_handler(message,product_update2) #Переход к следующей функции

def product_update2(message):
    telegram_id=message.from_user.id
    data['product_what_to_update'+str(telegram_id)]=message.text
    mybot.send_message(message.chat.id, 'Напишите на что хотите изменить:')
    mybot.register_next_step_handler(message,product_update3) #Переход к следующей функции

def product_update3(message):
    telegram_id=message.from_user.id
    title_to_update=data['product_title_to_update'+str(telegram_id)]
    what_to_update=data['product_what_to_update'+str(telegram_id)]
    query='update Banner set {!s}="{!s}" where Title="{!s}"'.format(what_to_update,message.text,title_to_update)
    con_to_insert(query)
    mybot.send_message(message.chat.id,'Данные обновлены')

def product_delete(message):
    query='delete from Banner where Title="{!s}"'.format(message.text)
    con_to_insert(query)
    mybot.send_message(message.chat.id, 'Материал удален')

def product_id(message): #Блок узнавания id продукта
    global data
    telegram_id=message.from_user.id
    product_id=message.text
    data['product_id'+str(telegram_id)]=product_id
    mybot.send_message(message.chat.id, 'Напишите название продукта')
    mybot.register_next_step_handler(message,product_title)

def product_title(message): #Блок узнавания названия
    global data
    telegram_id=message.from_user.id
    product_title=message.text
    data['product_title'+str(telegram_id)]=product_title
    mybot.send_message(message.chat.id, 'Напишите описание продукта')
    mybot.register_next_step_handler(message,product_description)

def product_description(message): #Блок узнавания объяснения
    global data
    telegram_id=message.from_user.id
    product_description=message.text
    data['product_description'+str(telegram_id)]=product_description
    mybot.send_message(message.chat.id, 'Напишите url-адресс изображения')
    mybot.register_next_step_handler(message,product_thumb_url)

def product_thumb_url(message): #Блок узнавания url-адреса изображения
    global data
    telegram_id=message.from_user.id
    product_thumb_url=message.text
    data['product_thumb_url'+str(telegram_id)]=product_thumb_url
    mybot.send_message(message.chat.id, 'Напишите сообщение, которое отсылает пользователь во время покупки позиции, по типу: Покупаю *название позиции*')
    mybot.register_next_step_handler(message,product_message)

def product_message(message): #Блок узнавания 'сделай мне'
    global data
    telegram_id=message.from_user.id
    product_message=message.text
    data['product_message'+str(telegram_id)]=product_message
    mybot.send_message(message.chat.id, 'Напишите название фото, обязательно с расширением!')
    mybot.register_next_step_handler(message,product_photo)

def product_photo(message): #Блок узнавания названия фото
    global data
    telegram_id=message.from_user.id
    product_photo=message.text
    data['product_photo'+str(telegram_id)]=product_photo
    mybot.send_message(message.chat.id, 'Напишите заглавие позиции при покупке')
    mybot.register_next_step_handler(message,product_database)

def product_database(message): #Блок добавления всей информации в БД
    global data
    telegram_id=message.from_user.id
    product_id=int(data['product_id'+str(telegram_id)])
    product_title=data['product_title'+str(telegram_id)]
    product_description=data['product_description'+str(telegram_id)]
    product_thumb_url=data['product_thumb_url'+str(telegram_id)]
    product_message=data['product_message'+str(telegram_id)]
    product_photo=data['product_photo'+str(telegram_id)]
    query="insert into Banner values({:d},'{!s}','{!s}','{!s}','{!s}','{!s}')".format(product_id,product_title,product_description,product_thumb_url,
                                                      product_message,product_photo)
    con_to_insert(query)
    mybot.send_message(message.chat.id, 'Данные загружены')

@mybot.inline_handler(lambda query: query.query=='Баннер')
def query_text(inline_query):
    number_of_lines=get_number_of_lines()
    res=[]
    for i in range (1,number_of_lines+1): #Результаты тут читаются из БД и добавляются в массив
        r=types.InlineQueryResultArticle('{!s}'.format(i),title='{!s}'.format(get_data_title(i)),description='{!s}'.format(get_data_description(i)),
        thumbnail_url='{!s}'.format(get_data_thumb_url(i)),
                                         input_message_content=types.InputTextMessageContent('{!s}'.format(get_data_message(i))))
        res.append(r)
    mybot.answer_inline_query(inline_query.id, res)

@mybot.inline_handler(lambda query: query.query=='Добро пожаловать!')
def new_user(inline_query):
    res1=[]
    r=types.InlineQueryResultArticle('1',title='Ссылка для приглашения',description='Ваш друг получит сообщение, в котором будет ссылка',
    thumbnail_url='https://cdn-icons-png.flaticon.com/512/52/52049.png?w=826&t=st=1686649031~exp=1686649631~hmac=de8def22a1df7769338a9e6967d98c7291b4af7e865775993c2996fbccd68648',
    input_message_content=types.InputTextMessageContent('Привет! Твой друг приглашает тебя сюда: https://t.me/TryAlexeyBot'))
    res1.append(r)
    mybot.answer_inline_query(inline_query.id, res1)
'''
@mybot.pre_checkout_query_handler(func=lambda query: True)
def checkout(pre_checkout_query): #Предпроверка оплаты
    mybot.answer_pre_checkout_query(pre_checkout_query.id, ok=True,
                                  error_message="В данный момент вы не можете купить этот товар")


@mybot.message_handler(content_types=['successful_payment'])
def got_payment(message): #Функция при успешной оплате
    telegram_id=message.from_user.id
    query="select * from orders where id='%s'" % telegram_id
    result=con(query)
    query="select number_order from orders where id='%s' order by number_order DESC limit 1" % telegram_id
    number_order=str(con(query))
    number_order=int(stroki_for_number(number_order))
    number_order=number_order+1
    code=telegram_id+number_order
    data['order_code'+str(telegram_id)]=code
    if result!=None:
        query="select number_order from orders where id='%s' order by number_order DESC limit 1" % telegram_id
        number_order=str(con(query))
        number_order=int(stroki_for_number(number_order))
        number_order=number_order+1
        query="insert into orders(id,number_order,name_of_order,order_code) values({:d},{:d},'{!s}',{:d})".format(telegram_id,number_order,message.successful_payment.invoice_payload,code) #Запрос в БД
        number_order=1
        con_to_insert(query)
    else:
        query="insert into orders(id,number_order,name_of_order,order_code) values({:d},{:d},'{!s}',{:d})".format(telegram_id,1,message.successful_payment.invoice_payload,code) #Запрос в БД
        number_order=1
        con_to_insert(query)
    query="select TelegramID from Users where Job='worker'"
    workers=str(con(query))
    workers=int(stroki_for_number(workers))
    query="select amount from products where label='{!s}'".format(message.successful_payment.invoice_payload)
    result=str(con(query))
    amount=int(stroki_for_number(result))
    tip=(message.successful_payment.total_amount-amount)//100
    mybot.send_message(workers,'Код: {!s}. Заказ: {!s}, чаевые: {!s}'.format(code,message.successful_payment.invoice_payload,tip))
    keyboard5=types.InlineKeyboardMarkup(row_width=2)
    key=types.InlineKeyboardButton(text='Сейчас 🔥',callback_data='now')
    key_5=types.InlineKeyboardButton(text='5 минут 🛎',callback_data='5_minutes')
    key_10= types.InlineKeyboardButton(text='10 минут ⏳', callback_data='10_minutes')
    key_15=types.InlineKeyboardButton(text='15 минут 🕑', callback_data='15_minutes')
    keyboard5.add(key,key_5,key_10,key_15)
    data['successful_payment.invoice_payload'+str(telegram_id)]=message.successful_payment.invoice_payload
    data['successful_payment.total_amount'+str(telegram_id)]=message.successful_payment.total_amount
    data['successful_payment.currency'+str(telegram_id)]=message.successful_payment.currency
    mybot.send_message(message.chat.id,
                     'Спасибо за покупку {!s} ценой {!s} {!s}! Предъявите код на кассе и приятного аппетита! Код: {!s} \nВыберите, через сколько вы заберёте товар.'.format(message.successful_payment.invoice_payload,
                                                                                                                                message.successful_payment.total_amount / 100, message.successful_payment.currency, code),
                     parse_mode='Markdown', reply_markup=keyboard5)

@mybot.callback_query_handler(func=lambda call: True)
def time_to_go(call):
    telegram_id=call.from_user.id
    code=data['order_code'+str(telegram_id)]
    query="select TelegramID from Users where Job='worker'"
    workers=str(con(query))
    workers=int(stroki_for_number(workers))
    query="select * from orders where id='%s'" % telegram_id
    result=con(query)
    query="select number_order from orders where id='%s' order by number_order DESC limit 1" % telegram_id
    number_order=str(con(query))
    number_order=int(stroki_for_number(number_order))
    code=telegram_id+number_order
    asuccessful_paymentinvoice_payload=data['successful_payment.invoice_payload'+str(telegram_id)]
    asuccessful_paymenttotal_amount=data['successful_payment.total_amount'+str(telegram_id)]
    asuccessful_paymentcurrency=data['successful_payment.currency'+str(telegram_id)]
    if call.data=="now": #Уточнение: call.data это callback_data, которую мы указали при объявлении кнопки
        mybot.send_message(workers,'Заказ под кодом: {!s} нужно отдать как можно скорее!'.format(code))
        mybot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text='Спасибо за покупку {!s} ценой {!s} {!s}! Предъявите код на кассе и приятного аппетита! Код: {!s} \nМы сделаем всё, чтобы отдать Ваш заказ максимально быстро.'.format(asuccessful_paymentinvoice_payload,
                                                                                                                                asuccessful_paymenttotal_amount / 100, asuccessful_paymentcurrency, code),reply_markup=None)
    elif call.data=="5_minutes": #Уточнение: call.data это callback_data, которую мы указали при объявлении кнопки
        mybot.send_message(workers,'Заказ под кодом: {!s} нужно отдать через 5 минут!'.format(code))
        mybot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text='Спасибо за покупку {!s} ценой {!s} {!s}! Предъявите код на кассе и приятного аппетита! Код: {!s} \nМы сделаем всё, чтобы отдать Ваш заказ через 5 минут.'.format(asuccessful_paymentinvoice_payload,
                                                                                                                                asuccessful_paymenttotal_amount / 100, asuccessful_paymentcurrency, code),reply_markup=None)
    elif call.data=='10_minutes':
        mybot.send_message(workers,'Заказ под кодом: {!s} нужно отдать через 10 минут!'.format(code))
        mybot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text='Спасибо за покупку {!s} ценой {!s} {!s}! Предъявите код на кассе и приятного аппетита! Код: {!s} \nМы сделаем всё, чтобы отдать Ваш заказ через 10 минут.'.format(asuccessful_paymentinvoice_payload,
                                                                                                                                asuccessful_paymenttotal_amount / 100, asuccessful_paymentcurrency, code),reply_markup=None)
    elif call.data=='15_minutes':
        mybot.send_message(workers,'Заказ под кодом: {!s} нужно отдать через 15 минут!'.format(code))
        mybot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text='Спасибо за покупку {!s} ценой {!s} {!s}! Предъявите код на кассе и приятного аппетита! Код: {!s} \nМы сделаем всё, чтобы отдать Ваш заказ через 15 минут.'.format(asuccessful_paymentinvoice_payload,
                                                                                                                                asuccessful_paymenttotal_amount / 100, asuccessful_paymentcurrency, code),reply_markup=None)
'''
print("Бот начал свою работу")
try:
    mybot.infinity_polling() #Бесконечная работа бота
except Exception as e:
    print(f"Произошла ошибка {e}")
