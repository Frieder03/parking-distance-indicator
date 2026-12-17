# Parking Distance Indicator – Final Presentation

Speaker notes for the final presentation (about 9–10 minutes including the live demo).
Slides: `final_presentation.pdf` in this folder.

| Speaker | Slides |
|---|---|
| Felix | 1–5 |
| Jarno | 6–10 |
| Frieder | 11–15 |

## 1. Parking Distance Indicator

[Felix · about 15 s] Hello, we are Felix, Jarno and Frieder. Our project is a parking distance indicator with a Raspberry Pi. I start with the problem and the prototype, Jarno explains how the measuring and the warnings work, and Frieder shows the communication, the dashboard, our results and a short live demo.

## 2. The problem

[Felix · about 25 s] When you reverse, the car itself hides what is right behind it. Low walls, posts or bicycles are easy to miss, and small parking accidents happen all the time. Newer cars have parking sensors, but many older cars and private garages don’t.

## 3. Our idea

[Felix · about 25 s] Our idea has three parts. Three ultrasonic sensors measure the distance behind the car and on both sides. LEDs and a buzzer warn the driver directly, this works without any network. And a web page shows all distances live, for example for someone who helps the driver.

## 4. The prototype

[Felix · about 35 s] This is our prototype. The black housing is the back of the car: one sensor points backwards and one to each side. Everything is connected to a Raspberry Pi 4 on the breadboard. We use three HC-SR04 ultrasonic sensors, three LEDs in green, yellow and red, and a buzzer.

## 5. Problems we had

[Felix · about 35 s] Not everything worked at once. At first no LED lit up, because both legs were in the same row of the breadboard, so the current went past the LED. The sensors send 5 volts on their echo pin, but the Raspberry Pi only takes 3.3 volts, so every sensor got a voltage divider with two resistors. And the university Wi-Fi blocked the public MQTT broker, so we connect the Raspberry Pi over mobile data instead. Now Jarno explains how the measuring works.

## 6. How the sensor measures

[Jarno · about 30 s] The sensor sends a short ultrasonic sound and waits for the echo. The Raspberry Pi measures how long that takes. The distance is the speed of sound, about 343 metres per second, times this time, divided by two, because the sound goes to the obstacle and back. For example, an echo after 1.75 milliseconds means 30 centimetres.

## 7. Three sensors, one at a time

[Jarno · about 30 s] With three sensors there is one more problem: they all use the same frequency. If two sensors measured at the same time, one could hear the other one’s echo and report a wrong distance. So the Raspberry Pi measures them one after another, with a short pause in between. The rear sensor is measured every second time, because it matters most. In a test we checked that two sensors never measure at the same time.

## 8. The warning

[Jarno · about 35 s] The warning has three levels. At 30 centimetres or more the green LED is on and the buzzer is quiet. Between 10 and 30 centimetres the yellow LED is on and the buzzer beeps, faster the closer you get. Below 10 centimetres the red LED is on and the buzzer gives a constant tone. The LEDs always show the rear sensor, the buzzer reacts to the closest obstacle, also on the sides. Both limits can be changed on the web page. Frieder now shows how the data gets to the browser.

## 9. The code

[Jarno · about 30 s] Now a quick look at the code. Everything is written in Python 3 and split into small files, each with one job. main.py has the main loop. sensor.py measures the distance of one sensor. leds.py and buzzer.py switch the outputs. mqtt_link.py sends the data, and dashboard.py is the web page with Flask. All pins and limits are in config.py, so we can change them in one place without touching the rest of the code.

## 10. The main loop (shortened)

[Jarno · about 45 s] This is the heart of the program, the main loop in main.py, a bit shortened. It runs forever and does four things. First it measures: the rear sensor in every round, left and right take turns, and we get the three distances. Second, the LEDs show the warning level of the rear distance. Third, the buzzer takes the smallest of the three distances, so it warns about the closest obstacle on any side. Fourth, it checks if the car is parked and sends everything over MQTT. Then it starts again, about six times per second. Frieder now explains where this data goes.

## 11. From the Pi to the browser

[Frieder · about 35 s] Now the communication. The Raspberry Pi sends every measurement over MQTT to a broker. The dashboard, a small Flask web server, receives the messages and shows them in the browser. When you change a setting in the browser, it goes back the same way to the Pi. The Pi and the dashboard never talk directly, both only need the broker. And if the Pi suddenly stops, the broker tells the dashboard, which then shows offline.

## 12. The dashboard

[Frieder · about 35 s] This is the dashboard on the real prototype. It shows all three distances, the warning level, and a simple view from above, where the car moves towards the wall. On the left nothing is close behind, so it is green and not parked. On the right an obstacle is close behind: red, and the car counts as parked, because the rear distance is below 20 centimetres. You can also change the limits and switch the buzzer off here.

## 13. Results

[Frieder · about 30 s] We first tested the software in a simulation on a laptop, then every part alone, and then the whole system on the Raspberry Pi. Everything works together: when we move an obstacle, the LEDs, the buzzer and the dashboard follow it, and the sensors never measure at the same time. What we did not do yet is an exact accuracy test with a tape measure.

## 14. Conclusion

[Frieder · about 20 s] To sum up: we built a working parking aid with three sensors, LEDs and a buzzer, and a live web page over MQTT. It meets all course requirements: Raspberry Pi, sensors, actuators, a communication protocol, a user interface, and everything in Python. Next steps would be sensors in the corners and a secure connection to the broker.

## 15. Live demo

[Frieder, all three · about 1.5 min] Now we show it live. 1) Move an obstacle slowly towards the rear sensor: green, yellow, red, the beeping gets faster. 2) Below 20 centimetres the dashboard says parked. 3) Hold something next to a side sensor: the buzzer beeps, the LEDs stay the same. 4) Change the red limit on the web page: the warning changes right away. 5) Stop the program: the dashboard shows offline. Then: thank you, questions?
