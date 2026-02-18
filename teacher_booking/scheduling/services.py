from datetime import datetime, timedelta
from django.utils import timezone
from scheduling.models import ScheduleSlot


def generate_slots(availability):
    slots = []
    today = timezone.localdate()

    target_day = availability.days

    current_day = today + timedelta(
        days=(target_day - today.weekday()) % 7
    )

    start_dt = datetime.combine(current_day, availability.start_time)
    end_dt = datetime.combine(current_day, availability.end_time)

    start_dt = timezone.make_aware(start_dt)
    end_dt = timezone.make_aware(end_dt)

    while start_dt + timedelta(minutes=availability.duration) <= end_dt:
        slot_end = start_dt + timedelta(minutes=availability.duration)

        slots.append(
            ScheduleSlot(
                teacher=availability.teacher,
                start_time=start_dt,
                end_time=slot_end
            )
        )
        start_dt = slot_end

    ScheduleSlot.objects.bulk_create(slots)






    # for i in range(7):
    #     current_date = today + timedelta(days=i)
    #     if current_date.weekday() == availability.days:
    #         start_dt = datetime.combine(current_date, availability.start_time)
    #         end_dt = datetime.combine(current_date, availability.end_time)
    #         start_dt = timezone.make_aware(start_dt)
    #         end_dt = timezone.make_aware(end_dt)

    #         temp_start = start_dt
    #         while temp_start + timedelta(minutes=availability.duration) <= end_dt:
    #             slot_end = start_dt + timedelta(minutes=availability.duration)
    #             slots.append(
    #                 ScheduleSlot(
    #                     teacher=availability.teacher,
    #                     start_time=start_dt,
    #                     end_time=slot_end
    #                     )
    #                 )
    #             temp_start = slot_end

    # ScheduleSlot.objects.bulk_create(slots,ignore_conflicts=True)