from aiogram.filters.callback_data import CallbackData

class GetQueueCallback(CallbackData, prefix="declare"):
    pass

class ClearQueueCallback(CallbackData, prefix="clear_queue"):
    pass

class RefreshQueueCallback(CallbackData, prefix="refresh_queue"):
    pass

class EndTurnCallback(CallbackData, prefix="end_turn"):
    user_id: int

class JoinQueueCallback(CallbackData, prefix="join_queue"):
    pass

class LeaveQueueCallback(CallbackData, prefix="leave_queue"):
    pass