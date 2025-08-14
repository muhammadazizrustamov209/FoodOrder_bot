from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database import is_admin_user, add_new_food, delete_food, get_all_foods  # database funksiyalari
import os

admin_router = Router()

# FSM holatlarini (states) belgilash
class AdminStates(StatesGroup):
    add_food_name = State()
    add_food_price = State()
    add_food_photo = State()

# admin komandasi uchun handler
@admin_router.message(Command('admin'))
async def handle_admin(message: Message):
    chat_id = message.from_user.id
    if is_admin_user(chat_id):
        text = (
            "<b>Admin panelga xush kelibsiz!</b>\n"
            "Bu yerda siz foydalanuvchilarni boshqarishingiz, statistikani ko'rishingiz "
            "va tizim sozlamalarini o'zgartirishingiz mumkin.\n"
            "<i>Ishingizga omad tilaymiz!</i>"
        )
        admin_keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="🍕 Taomlar"), KeyboardButton(text="🛒 Buyurtmalar")],
                [KeyboardButton(text="👥 Foydalanuvchilar"), KeyboardButton(text="🚪 Chiqish")],
            ],
            resize_keyboard=True
        )
        await message.answer(text=text, reply_markup=admin_keyboard, parse_mode='HTML')
    else:
        await message.answer('Siz admin emassiz!')

# Chiqish tugmasi uchun handler
@admin_router.message(F.text == "🚪 Chiqish")
async def close_admin_panel(message: Message):
    main_keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🍕 Taomlar"), KeyboardButton(text="🛒 Buyurtmalarim")],
            [KeyboardButton(text="✍️ Bog'lanish")]
        ],
        resize_keyboard=True
    )
    text = (
        "✅<b>Xush kelibsiz!</b>\n\n"
        "Endi siz <b>FoodOrder</b> botining barcha qulayliklaridan foydalanishingiz mumkin! 🥳\n\n"
        "⬇️ Quyidagi menyudan kerakli bo'limni tanlang:"
    )
    await message.answer(text=text, reply_markup=main_keyboard, parse_mode="HTML")


@admin_router.message(F.text == "🍕 Taomlar")
async def handle_foods_menu(message: Message):
    if not is_admin_user(message.from_user.id):
        return await message.answer('Siz admin emassiz!')
    foods_keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="👀 Ko'rish"), KeyboardButton(text="➕ Qo'shish")],
            [KeyboardButton(text="🗑 O'chirish"), KeyboardButton(text="⬅️ Orqaga")]
        ],
        resize_keyboard=True
    )
    await message.answer("Taomlarni boshqarish paneli:", reply_markup=foods_keyboard)



@admin_router.message(F.text == "⬅️ Orqaga")
async def handle_back_button(message: Message, state: FSMContext):
    await state.clear()
    
    admin_keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🍕 Taomlar"), KeyboardButton(text="🛒 Buyurtmalar")],
            [KeyboardButton(text="👥 Foydalanuvchilar"), KeyboardButton(text="🚪 Chiqish")],
        ],
        resize_keyboard=True
    )
    await message.answer("Admin panelga qaytdingiz.", reply_markup=admin_keyboard, parse_mode='HTML')


@admin_router.message(F.text == "➕ Qo'shish")
async def add_food_start(message: Message, state: FSMContext):
    if not is_admin_user(message.from_user.id):
        return await message.answer("Siz admin emassiz!")
    await message.answer("Yangi taom nomini kiriting:")
    await state.set_state(AdminStates.add_food_name)

@admin_router.message(AdminStates.add_food_name)
async def add_food_name_received(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Taom narxini kiriting (faqat raqam):")
    await state.set_state(AdminStates.add_food_price)

@admin_router.message(AdminStates.add_food_price)
async def add_food_price_received(message: Message, state: FSMContext):
    try:
        price = float(message.text)
        await state.update_data(price=price)
        await message.answer("Taom rasmini yuboring:")
        await state.set_state(AdminStates.add_food_photo)
    except ValueError:
        await message.answer("Narx noto'g'ri kiritildi. Iltimos, faqat raqam kiriting.")

@admin_router.message(AdminStates.add_food_photo, F.photo)
async def add_food_photo_received(message: Message, state: FSMContext):
    data = await state.get_data()
    food_name = data.get("name")
    food_price = data.get("price")
    photo_file_id = message.photo[-1].file_id

    add_new_food(food_name, food_price, photo_file_id)

    await message.answer(f"✅ Yangi taom qo'shildi!\nNomi: {food_name}\nNarxi: {food_price}")
    await state.clear()
@admin_router.message(F.text=="👀 Ko'rish")
async def get_all_foods_handler(message: Message):
    foods = get_all_foods()
    text = "<b>Barcha taomlar ro'yxati:</b>\n\n"
    if foods:
        for food in foods:
            text += f"ID: {food[0]}\nNomi: {food[1]}\nNarxi: {food[2]}\n\n"
    else:
        text = "Taomlar ro'yxati bo'sh."
    await message.answer(text, parse_mode="HTML")
@admin_router.message(F.text == "🗑 O'chirish")
async def delete_food_start(message: Message):
    if not is_admin_user(message.from_user.id):
        return await message.answer("Siz admin emassiz!")
    
    foods = get_all_foods()
    
    if not foods:
        return await message.answer("Hozirda hech qanday taom mavjud emas.")
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"❌ {food[1]}", callback_data=f"delete_food_{food[0]}")]
        for food in foods
    ])
    
    await message.answer("O'chirish uchun taomni tanlang:", reply_markup=keyboard)
@admin_router.callback_query(F.data.startswith("delete_food_"))
async def delete_food_callback(call: CallbackQuery):
    food_id = int(call.data.split("_")[2])
    
    delete_food(food_id)
    
    await call.message.edit_text(f"✅ Taom muvaffaqiyatli o'chirildi!")
    await call.answer("Taom o'chirildi!")
