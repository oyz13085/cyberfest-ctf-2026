"""Work out how far a badge clock has slipped since it was last corrected."""

SECONDS_LOST_PER_DAY = 4


def seconds_behind(days_offline):
    return days_offline * SECONDS_LOST_PER_DAY


if __name__ == "__main__":
    for day in range(1, 4):
        print(f"Day {day}: about {seconds_behind(day)} seconds behind")
