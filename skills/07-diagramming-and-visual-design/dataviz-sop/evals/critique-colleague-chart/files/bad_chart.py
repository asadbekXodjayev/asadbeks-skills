import matplotlib.pyplot as plt
import numpy as np

# Q3 customer satisfaction by branch (survey, n per branch in comments)
branches = ["Tashkent", "Samarkand", "Bukhara", "Namangan", "Andijan", "Fergana", "Nukus"]
satisfaction = [97.1, 96.4, 98.2, 95.9, 96.8, 97.5, 96.0]  # n = 412, 198, 51, 233, 187, 240, 23

# share of complaints by type
types = ["Delivery", "Price", "Quality", "Paperwork", "Staff", "Payment", "Returns", "Website", "Other"]
complaints = [24, 19, 15, 11, 9, 8, 6, 5, 3]

fig = plt.figure(figsize=(14, 6))

ax1 = fig.add_subplot(1, 2, 1)
colors = plt.cm.jet(np.linspace(0, 1, len(branches)))
ax1.bar(branches, satisfaction, color=colors)
ax1.set_ylim(95, 98.5)
ax1.set_title("Chart 1")
ax1.legend(ax1.patches, branches, loc="upper right")
ax1.grid(True, linestyle="--", linewidth=1.5)

ax2 = fig.add_subplot(1, 2, 2)
ax2.pie(complaints, labels=types, colors=plt.cm.rainbow(np.linspace(0, 1, len(types))),
        shadow=True, explode=[0.1] * len(types), startangle=90)
ax2.set_title("Complaints")

plt.savefig("q3_report_chart.png", dpi=72)
