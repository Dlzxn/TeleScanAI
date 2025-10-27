from aiogram.fsm.state import default_state, State, StatesGroup


class FSMChannelOrText(StatesGroup):
    data_from_the_user = State()
    channel = State()
    text = State()


class FSMDateSelection(StatesGroup):
    specific_day = State()
    date_range = State()
    from_date_to_present = State()
    all_messages = State()