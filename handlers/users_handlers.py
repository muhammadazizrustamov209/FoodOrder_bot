from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery, FSInputFile  
from database import is_registered_user, register_user, get_all_food, get_food_with_id
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

user_router=Router()

class RegisterState(StatesGroup):
    full_name=State()
    phone=State()

@user_router.message(CommandStart())
async def handle_start(message: Message):
    user= is_registered_user(message.from_user.id)
    if user is None:
        
        start_text = (
            "<b>🌿 Assalomu alaykum!</b>\n"
            "<b>FoodOrder</b> botiga xush kelibsiz! 😋\n\n"
            "Bu yerda siz:\n"
            "✅ Sevimli taomlaringizni tez va oson buyurtma qilishingiz,\n"
            "✅ Yetkazib berishni kuzatishingiz,\n"
            "✅ Hamyonbop narxlar bilan tanishishingiz mumkin!\n\n"
            "📋 Ro'yxatdan o'tish uchun quyidagi bir necha oddiy bosqichlarni bajaring.\n"
            "Bu sizning buyurtmalaringizni <i>tezroq</i> va <i>qulayroq</i> qilishimizga yordam beradi.\n\n"
            "🔵 <b>Keling, boshlaymiz!</b>"
        )
        register_button=ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="Ro'yxatdan o'tish")]
            ],
            resize_keyboard=True
            
        )
        await message.answer(text=start_text, reply_markup=register_button, parse_mode='HTML')
    else:
        main_keyboard=ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text='Taomlar'), KeyboardButton(text='Buyurtmalarim')],
                [KeyboardButton(text='Bog\'lanish')]
            ],
            resize_keyboard=True
        )
        registration_text = (
        "✅ <b>Xush kelibsiz!</b>\n\n"
        "Endi siz <b>FoodOrder</b> botining barcha qulayliklaridan foydalanishingiz mumkin! 😋\n\n"
        "ℹ️ Quyidagi menyudan kerakli bo‘limni tanlang:"
        )
        await message.answer(text=registration_text, reply_markup=main_keyboard, parse_mode='HTML')

@user_router.message(F.text=="Ro'yxatdan o'tish")
async def start_register(message: Message, state: FSMContext):
    await state.set_state(RegisterState.full_name)
    text= (
        "📝 <b>Ro‘yxatdan o‘tishni boshlaymiz!</b>\n\n"
        "📛 Iltimos, ismingizni kiriting:\n"
        "Masalan: <i>Ali</i> yoki <i>Shahnoza</i> 👇"
    )
    await message.answer(text=text, parse_mode='HTML')

@user_router.message(RegisterState.full_name)
async def get_full_name(message: Message, state: FSMContext):
    name=message.text
    await state.update_data(name=name)
    await state.set_state(RegisterState.phone)
    phone_text = (
        "📞 <b>Raqamingizni kiriting yoki yuboring:</b>\n\n"
        "Telefon raqamingizni quyidagi formatda kiriting:\n"
        "<i>+998991234567</i>\n\n"
        "Yoki qulaylik uchun pastdagi <b>📲 Raqamni yuborish</b> tugmasidan foydalaning 👇"
    )
    phone_keybord=ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Raqamni yuborish", request_contact=True)]
        ],
        resize_keyboard=True
        )
    
    await message.answer(phone_text, reply_markup=phone_keybord, parse_mode='HTML')
@user_router.message(RegisterState.phone)
async def get_phone(message: Message, state: FSMContext):
    if message.contact:
        phone = message.contact.phone_number
    else:
        phone = message.text

    data = await state.get_data()
    name = data['name']
    chat_id = message.from_user.id

    register_user(chat_id, name, phone)

    main_keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text='Taomlar'), KeyboardButton(text='Buyurtmalarim')],
            [KeyboardButton(text="Bog'lanish")]
        ],
        resize_keyboard=True,
        selective=True
    )

    registration_text = (
        "✅ <b>Ro'yxatdan o'tish muvaffaqiyatli yakunlandi!</b>\n\n"
        "Endi siz <b>FoodOrder</b> botining barcha qulayliklaridan foydalanishingiz mumkin! 😋\n\n"
        "ℹ️ Quyidagi menyudan kerakli bo‘limni tanlang:"
    )

    await message.answer(text=registration_text, reply_markup=main_keyboard, parse_mode='HTML')
    await state.clear()
    @user_router.message(F.text=='Bog\'lanish')
    async def contact(message: Message):
        support_text = (
            "📞 <b>Qo‘llab-quvvatlash xizmati</b>\n\n"
            "Agar sizda savollar, muammolar yoki takliflar bo‘lsa, <i>biz bilan bog‘lanishingiz mumkin.</i>\n\n"
            "📲 <b>Telegram:</b> <a href='https://t.me/muhammadaziz_r'>ADMIN</a>\n"
            "📩 <b>Email:</b> support@foodorder.uz\n"
            "⏰ Ish vaqti: Har kuni 09:00 – 22:00\n\n"
            "Sizga yordam berishdan mamnunmiz! 🤝"
        )
        await message.answer(text=support_text, parse_mode='HTML', disable_web_page_preview=True)
@user_router.message(F.text=='Taomlar')
async def get_foods(message: Message):
    text= "Quyidagi taomlardan birini tanlang"
    keyboard_list=[]
    foods=get_all_food()
    if foods is not None:
        for food in foods:
            keyboard_list.append([InlineKeyboardButton(text=food[1], callback_data=f"food_{food[0]}")])
    food_keyboards=InlineKeyboardButton(
        inline_keyboard=keyboard_list
    )
    await message.answer_photo (photo="https://www.nhlbi.nih.gov/sites/default/files/styles/16x9_crop/public/2025-03/Ultraprocessed%20foods%20display%202%20framed%20-%20shutterstock_2137640529_r.jpg?h=ab94ba44&itok=yrOIN-8T", caption=text, reply_markup=food_keyboards)
@user_router.callback_query(F.data.startswith("food_"))
async def choise_food(callback_query: CallbackQuery):
    data = callback_query.data.split('_')
    food_id = data[1]
    food = get_food_with_id(food_id)

    food_text = (
        f"<b>🍱 Taom:</b> {food[1]}\n"
        f"<b>💵 Narx:</b> {food[3]} $ \n\n"
        f"<i>📜 {food[4]}</i>\n\n"
        "Taom miqdorini pastagi tugmalar orqali belgilang 👇"
    )
