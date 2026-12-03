"""Draw the OpenMeteo weather station on the Inkplate 13.

The MicroPython version of Gui.cpp in the Arduino example. The Arduino fonts place text
by its baseline, and MicroPython places it by its top edge, so text() moves every line
up by the font's baseline to keep the same positions.
"""

import free_sans_24px
import free_sans_32px
import free_sans_bold_48px
import icons

BLACK = 0
WHITE = 1
RED = 3
BLUE = 4


class Gui:
    def __init__(self, inkplate):
        self.inkplate = inkplate
        self.voltage = 0.0

    # Write text with its baseline at y, like the Arduino version
    def text(self, x, y, s, font, colour):
        self.inkplate.set_font(font)
        self.inkplate.set_text_size(1)
        self.inkplate.set_text_color(colour)
        self.inkplate.print_text(x, y - font.baseline(), s)

    def draw_background(self):
        self.inkplate.draw_rect(0, 0, 1600, 291, BLACK)
        self.inkplate.fill_rect(1033, 0, 567, 291, BLACK)
        self.inkplate.fill_rect(0, 291, 467, 679, BLACK)
        self.inkplate.fill_rect(467, 970, 1133, 230, BLACK)

    def error(self, first, second):
        self.inkplate.clear_display()
        self.text(50, 150, first, free_sans_32px, BLACK)
        self.text(50, 200, second, free_sans_32px, BLACK)
        self.inkplate.display()

    def wifi_error(self):
        self.error("WiFi connection failed.", "Check credentials or try again.")

    def api_error(self):
        self.error("HTTP request failed.", "Check API URL or try again.")

    @staticmethod
    def voltage_to_percentage(voltage):
        if voltage >= 4.2:
            return 100
        if voltage <= 3.0:
            return 0
        return int((voltage - 3.0) / (4.2 - 3.0) * 100)

    @staticmethod
    def weather_icon(code):
        if code == 0:
            return icons.clear_sky
        if code in (1, 2, 3):
            return icons.partly_cloudy
        if code in (45, 48):
            return icons.fog
        if code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82):
            return icons.rain
        if code in (71, 73, 75, 77, 85, 86):
            return icons.snow
        if code in (95, 96, 99):
            return icons.storm
        return icons.gray

    @staticmethod
    def battery_icon(percentage):
        if percentage >= 75:
            return icons.full_battery
        if percentage >= 50:
            return icons.high_battery
        if percentage >= 25:
            return icons.half_battery
        return icons.low_battery

    def draw_temperature_precip_graph(self, data):
        graph_x, graph_y, graph_width, graph_height = 520, 370, 1040, 590
        self.text(490, 335, "Hourly temperature and precipitation", free_sans_32px, BLACK)

        margin_x, margin_y = 30, 40
        chart_left = graph_x + margin_x
        chart_bottom = graph_y + graph_height - margin_y
        chart_top = graph_y + margin_y
        plot_height = graph_height - 2 * margin_y
        label = data["temperature_label"]
        temps = data["hourly_temps"]

        # Two degrees of room above and below the warmest and the coldest hour
        temp_min = min(temps) - 2
        temp_max = max(temps) + 2
        temp_mid = (temp_min + temp_max) / 2
        temp_range = (temp_max - temp_min) or 1
        x_step = (graph_width - 2 * margin_x) / 5.0

        def temp_y(t):
            return int(chart_bottom - (t - temp_min) / temp_range * plot_height)

        # The two axes
        self.inkplate.draw_line(chart_left, chart_top, chart_left, chart_bottom, BLACK)
        self.inkplate.draw_line(chart_left, chart_bottom, graph_x + graph_width + 20, chart_bottom, BLACK)

        # The lowest, middle and highest temperature beside the axis, at least 20 pixels apart
        y_min, y_mid, y_max = temp_y(temp_min), temp_y(temp_mid), temp_y(temp_max)
        if abs(y_max - y_min) < 20:
            y_max = y_min + 20 - abs(y_max - y_min)
        if abs(y_mid - y_min) < 20:
            y_mid = y_min + 20 - abs(y_mid - y_min)
        if abs(y_max - y_mid) < 20:
            y_max = y_mid + 20 - abs(y_max - y_mid)
        self.text(chart_left - 70, y_min - 20, "{:.1f}{}".format(temp_min, label), free_sans_24px, BLUE)
        self.text(chart_left - 70, y_mid, "{:.1f}{}".format(temp_mid, label), free_sans_24px, BLACK)
        self.text(chart_left - 70, y_max + 20, "{:.1f}{}".format(temp_max, label), free_sans_24px, RED)

        # A blue bar for the chance of rain in each hour, with the number above it
        for i in range(6):
            x = int(chart_left + i * x_step)
            bar_height = int(data["hourly_precip"][i] / 100 * plot_height)
            y = chart_bottom - bar_height
            if bar_height > 10:
                self.inkplate.fill_rect(x + 20, y + 10, 15, bar_height - 10, BLUE)
            self.text(x + 17, y - 5, "{:.0f}%".format(data["hourly_precip"][i]), free_sans_24px, BLACK)

        # The temperature line from hour to hour
        for i in range(5):
            x1 = int(chart_left + i * x_step)
            x2 = int(chart_left + (i + 1) * x_step)
            self.inkplate.draw_line(x1, temp_y(temps[i]), x2, temp_y(temps[i + 1]), BLACK)

        # The hours under the axis
        for i in range(6):
            x = int(chart_left + i * x_step)
            self.text(x + 3, chart_bottom + 20, data["hourly_times"][i], free_sans_24px, BLACK)

    def display_weather_data(self, data, city, username):
        label = data["temperature_label"]

        # Top left: the city, the temperature and the weather now
        self.inkplate.draw_bitmap(40, 40, icons.gray, 48, 48, BLACK)
        self.text(110, 75, city, free_sans_bold_48px, BLACK)
        self.inkplate.draw_bitmap(40, 100, icons.thermometer, 48, 48, BLACK)
        self.text(110, 135, "{:.2f}{}".format(data["current_temp"], label), free_sans_32px, BLACK)
        self.inkplate.draw_bitmap(40, 160, self.weather_icon(data["weather_code"]), 48, 48, BLACK)
        self.text(110, 200, data["weather_description"], free_sans_32px, BLACK)

        # Top right, white on black: the battery, the date, the time of this update and the name
        battery = self.voltage_to_percentage(self.voltage)
        self.inkplate.draw_bitmap(1100, 25, self.battery_icon(battery), 48, 48, WHITE)
        y = 60
        self.text(1150, y, str(battery) + "%", free_sans_32px, WHITE)
        y += 60
        self.text(1100, y, data["last_updated_date"], free_sans_32px, WHITE)
        y += 60
        self.text(1100, y, "Last refresh: " + data["last_updated_time"], free_sans_32px, WHITE)
        y += 60
        self.text(1100, y, username, free_sans_32px, WHITE)

        # Left column, white on black: the details of today
        y = 375
        for line in ("Feels like: {:.2f}{}".format(data["feels_like"], label),
                     "Sunrise: " + data["sunrise"],
                     "Sunset: " + data["sunset"],
                     "UV index: {:.2f}".format(data["uv_index"]),
                     "Wind: {:.2f}{}".format(data["wind_speed"], data["speed_label"]),
                     "Precipitation: {:.2f} %".format(data["precipitation"])):
            self.text(50, y, line, free_sans_32px, WHITE)
            y += 105

        # Bottom strip, white on black: seven days with an icon, the highest and the lowest temperature
        start_x, start_y, icon_size, margin = 530, 1015, 48, 25
        day_width = 64 + margin + 63
        for i in range(7):
            x = start_x + i * day_width
            self.text(x + 15, start_y, data["daily_names"][i], free_sans_32px, WHITE)
            self.inkplate.draw_bitmap(x + 15, start_y + 20, self.weather_icon(data["daily_codes"][i]),
                                      icon_size, icon_size, WHITE)
            arrow_y = start_y + 30 + 64 + margin + 5 + 3
            self.inkplate.fill_triangle(x, arrow_y, x - 4, arrow_y + 6, x + 4, arrow_y + 6, WHITE)
            self.text(x + 10, arrow_y + 8, "{:.2f}{}".format(data["daily_max"][i], label), free_sans_32px, WHITE)
            arrow_y += 30
            self.inkplate.fill_triangle(x, arrow_y + 6, x - 4, arrow_y, x + 4, arrow_y, WHITE)
            self.text(x + 10, arrow_y + 14, "{:.2f}{}".format(data["daily_min"][i], label), free_sans_32px, WHITE)

        # Bottom left: day or night
        if data["is_day"]:
            self.inkplate.draw_bitmap(100, 1050, icons.clear_sky, 48, 48, BLACK)
            self.text(170, 1085, "Daytime", free_sans_bold_48px, BLACK)
        else:
            self.inkplate.draw_bitmap(100, 1050, icons.moon, 48, 48, BLACK)
            self.text(170, 1085, "Nighttime", free_sans_bold_48px, BLACK)

        self.draw_temperature_precip_graph(data)
        self.inkplate.display()
