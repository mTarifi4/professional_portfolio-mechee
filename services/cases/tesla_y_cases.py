# services/static_cases.py
import os

TESLA_MODEL_Y_CASES = {
  "gearbox_fluid_rear_drive_unit_3du_drain_and_refill": {
    "title": "Gearbox Fluid - Rear Drive Unit (3DU) (Drain and Refill)",
    "url": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-411B3CD5-2F03-465F-A72C-3E1B68EA7F76.html",
    "global_warnings_notes": [
      "Note: Unless otherwise explicitly stated in the procedure, the above correction code and FRT reflect all of the work required to perform this procedure, including the linked procedures.",
      "Note: See Personal Protection to make sure wearing proper PPE when performing the below procedure."
    ],
    "sections": [
      {
        "title": "Drain",
        "steps": [
          {
            "order": 1,
            "type": "reference",
            "action": "Raise and support the vehicle on a 2 post lift.",
            "detail": "Raise and support the vehicle on a 2 post lift. See Raise Vehicle - 2 Post Lift.",
            "reference_id": "raise_vehicle_2_post_lift",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 2,
            "type": "standard",
            "action": "Open all doors and lower all windows.",
            "detail": "Open all doors and lower all windows.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 3,
            "type": "reference",
            "action": "Remove the rear underhood apron.",
            "detail": "Remove the rear underhood apron. See Underhood Apron - Rear (Remove and Replace).",
            "reference_id": "underhood_apron_rear_remove_and_replace",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 4,
            "type": "reference",
            "action": "Disconnect 12V power.",
            "detail": "Disconnect 12V power. See 12V/LV Power (Disconnect and Connect).",
            "reference_id": "12v_lv_power_disconnect_and_connect",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 5,
            "type": "reference",
            "action": "Remove the mid aero shield panel.",
            "detail": "Remove the mid aero shield panel. See Panel - Aero Shield - Rear (Remove and Replace).",
            "reference_id": "panel_aero_shield_rear_remove_and_replace",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 6,
            "type": "standard",
            "action": "Disconnect the electrical connector from the oil pump.",
            "detail": "Disconnect the electrical connector from the oil pump.",
            "image_ref": "gearbox_fluid_rear_drive_unit_3du_drain_and_refill_06.jpg",
            "image_link": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-156A92F9-62DD-4667-9373-4D8DDC13E0B9-online-en-US.png",
            "notes": []
          },
          {
            "order": 7,
            "type": "standard",
            "action": "Position an oil drain container underneath the rear drive unit oil filter and oil pump.",
            "detail": "Position an oil drain container underneath the rear drive unit oil filter and oil pump.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 8,
            "type": "standard",
            "action": "Use the oil filter socket to remove the oil filter from the rear drive unit.",
            "detail": "Use the oil filter socket to remove the oil filter from the rear drive unit. Note: Tesla recommends that the oil filter is replaced with a new one upon removal. Any oil filter with visible corrosion or leaks must be replaced.",
            "image_ref": "gearbox_fluid_rear_drive_unit_3du_drain_and_refill_08.jpg",
            "image_link": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-41FE3C18-0BBB-41DB-98C1-EC1F6FD13F20-online-en-US.png",
            "notes": [
              "Note: Tesla recommends that the oil filter is replaced with a new one upon removal. Any oil filter with visible corrosion or leaks must be replaced."
            ]
          },
          {
            "order": 9,
            "type": "standard",
            "action": "Remove the bolts (x2) that attach the rear drive unit oil pump to the rear drive unit.",
            "detail": "Remove the bolts (x2) that attach the rear drive unit oil pump to the rear drive unit. Tip: Use of the following tool(s) is recommended: EPL10 socket 4 in extension.",
            "image_ref": "gearbox_fluid_rear_drive_unit_3du_drain_and_refill_09.jpg",
            "image_link": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-2E454B11-54DC-4C4E-BD83-C6E715C06FC2-online-en-US.png",
            "notes": [
              "Tip: Use of the following tool(s) is recommended: EPL10 socket 4 in extension."
            ]
          },
          {
            "order": 10,
            "type": "standard",
            "action": "Remove the oil pump from the rear drive unit using a flat head screwdriver at two different locations, and then allow the gearbox fluid to drain.",
            "detail": "Remove the oil pump from the rear drive unit using a flat head screwdriver at two different locations, and then allow the gearbox fluid to drain. Note: Use the rear drive unit casting as leverage to loosen the oil pump, and then pull the oil pump away. Note: Allow at least 10 minutes for the gearbox fluid to drain from the rear drive unit, or until a slow drip exits the rear drive unit.",
            "image_ref": None,
            "notes": [
              "Note: Use the rear drive unit casting as leverage to loosen the oil pump, and then pull the oil pump away.",
              "Note: Allow at least 10 minutes for the gearbox fluid to drain from the rear drive unit, or until a slow drip exits the rear drive unit."
            ]
          },
          {
            "order": 11,
            "type": "standard",
            "action": "Remove the fill plug from the rear drive unit.",
            "detail": "Remove the fill plug from the rear drive unit.",
            "image_ref": "gearbox_fluid_rear_drive_unit_3du_drain_and_refill_11.jpg",
            "image_link": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-8C28524B-A388-4532-A30F-5399DE90A359-online-en-US.png",
            "notes": []
          }
        ]
      },
      {
        "title": "Refill",
        "steps": [
          {
            "order": 12,
            "type": "standard",
            "action": "Inspect the seal on the oil filter, the O-ring on the fill plug, and the O-rings (x3) on the oil pump.",
            "detail": "Inspect the seal on the oil filter, the O-ring on the fill plug, and the O-rings (x3) on the oil pump. Verify there is one O-ring on the fill plug and three O-rings on the oil pump, and the oil filter seal is staying properly on the oil filter. Make sure no O-rings or seal is stuck in the rear drive unit assembly. If one of the O-rings on the oil pump is damaged, replace all the three o-rings. If the O-ring on the fill plug is damaged, install a new fill plug.",
            "image_ref": "gearbox_fluid_rear_drive_unit_3du_drain_and_refill_12.jpg",
            "image_link": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-4DD5F9EE-55AB-454C-9E3E-0C5D19C13732-online-en-US.jpg",            
            "notes": []
          },
          {
            "order": 13,
            "type": "standard",
            "action": "Lubricate the oil pump O-ring (x3) with new gearbox fluid, and then reinstall the oil pump onto the rear drive unit assembly.",
            "detail": "Lubricate the oil pump O-ring (x3) with new gearbox fluid, and then reinstall the oil pump onto the rear drive unit assembly. Note: Refer to Fluids and Capacities to determine which gearbox fluid is applicable.",
            "image_ref": "gearbox_fluid_rear_drive_unit_3du_drain_and_refill_13.jpg",
            "image_link": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-3D85F560-71AB-4BAC-85E8-B5E47EDBF239-online-en-US.jpg",
            "notes": [
              "Note: Refer to Fluids and Capacities to determine which gearbox fluid is applicable."
            ]
          },
          {
            "order": 14,
            "type": "standard",
            "action": "Install the bolts (x2) that attach the oil pump to the rear drive unit.",
            "detail": "Install the bolts (x2) that attach the oil pump to the rear drive unit. (Torque: 5 Nm / 3.7 lbs-ft + 20 degrees). Tip: Use of the following tool(s) is recommended: EPL10 socket 4 in extension.",
            "image_ref": "gearbox_fluid_rear_drive_unit_3du_drain_and_refill_14.jpg",
            "image_link": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-2E454B11-54DC-4C4E-BD83-C6E715C06FC2-online-en-US.png",
            "notes": [
              "Tip: Use of the following tool(s) is recommended: EPL10 socket 4 in extension."
            ]
          },
          {
            "order": 15,
            "type": "standard",
            "action": "Apply a light coat of new gearbox fluid to the O-ring seal of a new oil filter, and then install the new filter onto the rear drive unit.",
            "detail": "Apply a light coat of new gearbox fluid to the O-ring seal of a new oil filter, and then install the new filter onto the rear drive unit. (Torque: 3 Nm / 2.2 lbs-ft + 135 degrees). Note: Refer to Fluids and Capacities to determine which gearbox fluid is applicable. Note: Tesla recommends that the oil filter is replaced with a new one upon removal. Any oil filter with visible corrosion or leaks must be replaced.",
            "image_ref": "gearbox_fluid_rear_drive_unit_3du_drain_and_refill_15.jpg",
            "image_link": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-41FE3C18-0BBB-41DB-98C1-EC1F6FD13F20-online-en-US.png",
            "notes": [
              "Note: Refer to Fluids and Capacities to determine which gearbox fluid is applicable.",
              "Note: Tesla recommends that the oil filter is replaced with a new one upon removal. Any oil filter with visible corrosion or leaks must be replaced."
            ]
          },
          {
            "order": 16,
            "type": "standard",
            "action": "Using the measure and fill kit, fill the container with 2300 mL of new gearbox fluid.",
            "detail": "Using the measure and fill kit, fill the container with 2300 mL of new gearbox fluid. Note: Refer to Fluids and Capacities to determine which gearbox fluid is applicable.",
            "image_ref": None,
            "notes": [
              "Note: Refer to Fluids and Capacities to determine which gearbox fluid is applicable."
            ]
          },
          {
            "order": 17,
            "type": "standard",
            "action": "Connect the 12V power supply to the oil pump using the oil pump switchbox special tool and the XP-10 jump pack.",
            "detail": "Connect the 12V power supply to the oil pump using the oil pump switchbox special tool and the XP-10 jump pack. Cut both the input and output hoses of the fluid transfer pump to approximately 26\" (66 cm). Insert the output hose of the fluid transfer pump into the fill hole of the rear drive unit until fully seated, and then pull the output hose back 5mm.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 18,
            "type": "standard",
            "action": "Set up the fill process by putting the container with the measured new gearbox fluid in the drain basket, and then fully submerge the input hose of the fluid transfer pump and prime the pump.",
            "detail": "Set up the fill process by putting the container with the measured new gearbox fluid in the drain basket, and then fully submerge the input hose of the fluid transfer pump and prime the pump.",
            "image_ref": "gearbox_fluid_rear_drive_unit_3du_drain_and_refill_18.jpg",
            "image_link": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-A22EAA10-7748-4E3A-9A95-4712CECB2D07-online-en-US.jpg",
            "notes": []
          },
          {
            "order": 19,
            "type": "standard",
            "action": "With an assistant, pump the new gearbox fluid into the rear drive unit assembly.",
            "detail": "With an assistant, pump the new gearbox fluid into the rear drive unit assembly. Note: Refer to Fluids and Capacities to determine which gearbox fluid is applicable. Note: The minimum refill capacity of the rear drive unit assembly is 2.1 liters. Using excess gearbox fluid in the fill container allows the oil pump to dispense the full 2.1L without drawing air. Make sure that there is less than 200mL left when completed. Pumping the full 2.3 liters is not required.",
            "image_ref": "gearbox_fluid_rear_drive_unit_3du_drain_and_refill_19.jpg",
            "image_link": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-0CC2F822-A180-4F73-8401-F1941F2592CE-online-en-US.jpg",
            "notes": [
              "Note: Refer to Fluids and Capacities to determine which gearbox fluid is applicable.",
              "Note: The minimum refill capacity of the rear drive unit assembly is 2.1 liters. Using excess gearbox fluid in the fill container allows the oil pump to dispense the full 2.1L without drawing air."
            ]
          },
          {
            "order": 20,
            "type": "standard",
            "action": "Pump 5 full strokes from the fluid container with the manual pump.",
            "detail": "Pump 5 full strokes from the fluid container with the manual pump. Run the oil pump via the switch box for the entire fill, and then keep running the oil pump until the fill plug is installed. Caution: Do not run the oil pump dry. Caution: If the oil pump is not running and the fill plug is not installed, the gearbox fluid will drain from the fill plug within 10 seconds.",
            "image_ref": "gearbox_fluid_rear_drive_unit_3du_drain_and_refill_20.jpg",
            "image_link": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-3B6073A8-842D-40D2-A489-5231FD73DB88-online-en-US.jpg",
            "notes": [
              "Caution: Do not run the oil pump dry.",
              "Caution: If the oil pump is not running and the fill plug is not installed, the gearbox fluid will drain from the fill plug within 10 seconds."
            ]
          },
          {
            "order": 21,
            "type": "standard",
            "action": "Install a new fill plug O-ring onto the fill plug, and then install the fill plug into the rear drive unit.",
            "detail": "Install a new fill plug O-ring onto the fill plug, and then install the fill plug into the rear drive unit. (Torque: 15 Nm / 11.1 lbs-ft).",
            "image_ref": "gearbox_fluid_rear_drive_unit_3du_drain_and_refill_21.jpg",
            "image_link": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-8C28524B-A388-4532-A30F-5399DE90A359-online-en-US.png",
            "notes": []
          },
          {
            "order": 22,
            "type": "standard",
            "action": "Remove the oil drain container from underneath the drive unit.",
            "detail": "Remove the oil drain container from underneath the drive unit. Disconnect the oil pump switchbox and XP-10 jump pack from the oil pump. Connect the oil pump electrical connector, and then engage the locking tab. Important: Perform a push-pull test to verify that the connector is fully attached.",
            "image_ref": "gearbox_fluid_rear_drive_unit_3du_drain_and_refill_22.jpg",
            "image_link": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-156A92F9-62DD-4667-9373-4D8DDC13E0B9-online-en-US.png",
            "notes": [
              "Important: Perform a push-pull test to verify that the connector is fully attached."
            ]
          },
          {
            "order": 23,
            "type": "reference",
            "action": "Reconnect 12V power.",
            "detail": "Reconnect 12V power. See 12V/LV Power (Disconnect and Connect).",
            "reference_id": "12v_lv_power_disconnect_and_connect",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 24,
            "type": "standard",
            "action": "If the drive unit oil pump was replaced: Perform a software reinstall.",
            "detail": "If the drive unit oil pump was replaced: Perform a software reinstall. See Software Reinstall - Touchscreen. Connect to the vehicle with Toolbox 3.0. In Toolbox, click the play button next to TEST-SELF_DIR_X_OIL-PUMP-PRESSUREvia Toolbox and select Run. Note: This test might take up to 5 times to successfully run. If this test keeps failing, add additional fluid, if needed.",
            "image_ref": None,
            "notes": [
              "Note: This test might take up to 5 times to successfully run. If this test keeps failing, add additional fluid, if needed."
            ]
          },
          {
            "order": 25,
            "type": "reference",
            "action": "Install the mid aero shield panel.",
            "detail": "Install the mid aero shield panel. See Panel - Aero Shield - Rear (Remove and Replace).",
            "reference_id": "panel_aero_shield_rear_remove_and_replace",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 26,
            "type": "reference",
            "action": "Install the rear underhood apron.",
            "detail": "Install the rear underhood apron. See Underhood Apron - Rear (Remove and Replace).",
            "reference_id": "underhood_apron_rear_remove_and_replace",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 27,
            "type": "standard",
            "action": "Remove the vehicle from the lift.",
            "detail": "Remove the vehicle from the lift.",
            "image_ref": "gearbox_fluid_rear_drive_unit_3du_drain_and_refill_27.jpg",
            "image_link": None,
            "notes": []
          }
        ]
      }
    ]
  },
  "12v_lv_power_disconnect_and_connect": {
    "title": "12V/LV Power (Disconnect and Connect)",
    "url": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-E11A35CC-1803-41C5-87F0-D7868FA3E51F.html",
    "global_warnings_notes": [
      "Warning: Prepare for these conditions before disconnecting 12V power: Closed windows might shatter if the door is opened. Closed doors might cause a lockout condition.",
      "Warning: Do not disconnect 12V power while the climate control system is operational."
    ],
    "sections": [
      {
        "title": "Disconnect (Lead Acid)",
        "steps": [
          {
            "order": 1,
            "type": "standard",
            "action": "Power off the climate control system.",
            "detail": "On the touchscreen, power off the climate control system, and wait at least 30 seconds for the climate control system to completely shut down.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 2,
            "type": "standard",
            "action": "Loosen the nut that attaches the 12V battery negative cable to the battery.",
            "detail": "Loosen the nut that attaches the 12V battery negative cable to the battery, and then disconnect the cable from the battery. Caution: Disconnect the 12V battery negative cable before disconnecting the first responder loop.",
            "image_ref": "12v_lv_power_disconnect_and_connect_lead_acid_02.jpg",
            "image_link": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-FB8915D0-3FFA-4D62-8681-7BC99354E90F-online-en-US.jpg",
            "notes": ["Caution: Disconnect the 12V battery negative cable before disconnecting the first responder loop."]
          },
          {
            "order": 3,
            "type": "standard",
            "action": "Disconnect the first responder loop.",
            "detail": "Locate the first responder loop next to the RH side of the 12V auxiliary battery. Slide the red locking tab back, press the black tab, and then disconnect the first responder loop.",
            "image_ref": "12v_lv_power_disconnect_and_connect_lead_acid_03.jpg",
            "image_link": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-63683558-62A7-454D-8A3C-79F1DC9B4289-online-en-US.png",
            "notes": []
          }
        ]
      },
      {
        "title": "Disconnect (Li-Ion)",
        "steps": [
          {
            "order": 1,
            "type": "standard",
            "action": "Disconnect the LV battery connector from the LV battery.",
            "detail": "Release the green locking tab, pull the black connector lock outwards to release the connector, and then pull up to disconnect the connector.",
            "image_ref": "12v_lv_power_disconnect_and_connect_li_ion_01.jpg",
            "image_link": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-0545441E-15DF-400C-B0CF-4D5446069D24-online-en-US.jpg",
            "notes": []
          },
          {
            "order": 2,
            "type": "standard",
            "action": "Disconnect the first responder loop.",
            "detail": "Disconnect the first responder loop. Note: Before proceeding to service the vehicle, allow 2 minutes for all electrical circuits to discharge.",
            "image_ref": "12v_lv_power_disconnect_and_connect_li_ion_02.jpg",
            "image_link": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-63683558-62A7-454D-8A3C-79F1DC9B4289-online-en-US.png",
            "notes": []
          }
        ]
      }
    ]
  },
  "sensor_tpms_remove_and_replace": {
    "title": "Sensor - TPMS (Remove and Replace)",
    "url": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-94A86A48-73F0-454B-9387-A1E99C2F3D14.html",
    "global_warnings_notes": [
      "Note: Unless otherwise explicitly stated in the procedure, the above correction code and FRT reflect all of the work required to perform this procedure, including the linked procedures.",
      "Note: Do not stack correction codes unless explicitly told to do so.",
      "Note: See Personal Protection to make sure wearing proper PPE when performing the below procedure.",
      "Note: See Ergonomic Precautions for safe and healthy working practices."
    ],
    "sections": [
      {
        "title": "Remove",
        "steps": [
          {
            "order": 1,
            "type": "reference",
            "action": "Remove the wheel.",
            "detail": "Remove the wheel. See Wheel Assembly (Remove and Install).",
            "reference_id": "wheel_assembly_remove_and_install",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 2,
            "type": "standard",
            "action": "Place the wheel on the tire changer.",
            "detail": "Place the wheel on the tire changer, with the outside of the wheel facing up.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 3,
            "type": "standard",
            "action": "Insert the center clamp.",
            "detail": "Insert the center clamp.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 4,
            "type": "standard",
            "action": "Tighten the cone on the center clamp.",
            "detail": "Tighten the cone on the center clamp.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 5,
            "type": "standard",
            "action": "Remove the valve stem cap.",
            "detail": "Remove the valve stem cap and the valve core, and allow the tire to deflate.",
            "image_ref": None,
            "notes": [
              "Warning: Exercise caution as tire rapidly deflates. Wear appropriate PPE."
            ]
          },
          {
            "order": 6,
            "type": "standard",
            "action": "Position the upper bead roller.",
            "detail": "Position the upper bead roller at the edge of the rim.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 7,
            "type": "standard",
            "action": "Rotate tire to loosen upper bead.",
            "detail": "Rotate the tire to loosen the upper bead. Lubricate the bead as the tire rotates.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 8,
            "type": "standard",
            "action": "Compress bead to expose TPMS sensor.",
            "detail": "Position the upper bead roller approximately 100 mm from the valve stem, and then compress the bead to expose the TPMS sensor.",
            "image_ref": "expose-tpms-sensor.png",
            "notes": []
          },
          {
            "order": 9,
            "type": "standard",
            "action": "Remove the TexposPMS sensor nut and sensor.",
            "detail": "Remove the nut that attaches the TPMS sensor to the wheel, and then remove the TPMS sensor.",
            "image_ref": None,
            "notes": [
              "Tip: Use of the following tool(s) is recommended: 11 mm deep socket, Ratchet/torque wrench"
            ]
          }
        ]
      },
      {
        "title": "Install",
        "steps": [
          {
            "order": 1,
            "type": "standard",
            "action": "Remove valve stem cap from new sensor.",
            "detail": "Remove the valve stem cap from the new TPMS sensor.",
            "image_ref": "install1.jpg",
            "notes": []
          },
          {
            "order": 2,
            "type": "standard",
            "action": "Remove the nut from the valve stem.",
            "detail": "Remove the nut from the valve stem.",
            "image_ref": "install1.jpg",
            "notes": [
              "Tip: Use of the following tool(s) is recommended: 11 mm deep socket, Ratchet/torque wrench"
            ]
          },
          {
            "order": 3,
            "type": "standard",
            "action": "Clean the TPMS sensor mounting hole.",
            "detail": "Use an IPA wipe to thoroughly clean the inside and outside of the TPMS sensor mounting hole.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 4,
            "type": "standard",
            "action": "Install the TPMS sensor.",
            "detail": "Install the TPMS sensor so that it fits closely to the wheel.",
            "image_ref": "install4.png",
            "notes": [
              "Note: Verify the TPMS seal is fully seated against the base. Failure to do so could cause damage to the seal during installation."
            ]
          },
          {
            "order": 5,
            "type": "standard",
            "action": "Install the TPMS sensor nut.",
            "detail": "Install the nut that secures the TPMS sensor to the wheel. Torque: 8 Nm (5.9 lbs-ft).",
            "image_ref": "install5.png",
            "notes": [
              "Tip: Use of the following tool(s) is recommended: 11 mm deep socket, Ratchet/torque wrench"
            ]
          },
          {
            "order": 6,
            "type": "standard",
            "action": "Release upper bead roller and seat bead.",
            "detail": "Release the upper bead roller, and allow the bead to seat against the wheel.",
            "image_ref": None,
            "notes": [
              "Note: Use lubrication around the tire bead."
            ]
          },
          {
            "order": 7,
            "type": "standard",
            "action": "Inflate the tire.",
            "detail": "Remove the valve stem core, and inflate the tire to seat the bead.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 8,
            "type": "standard",
            "action": "Install valve stem core and remove wheel.",
            "detail": "Install the valve stem core, and then remove the wheel from the tire changer.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 9,
            "type": "reference",
            "action": "Re-balance the wheel.",
            "detail": "Re-balance the wheel. See Tire - Front - LH (Balance).",
            "reference_id": "tire_front_lh_balance",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 10,
            "type": "standard",
            "action": "Reinstall the wheel.",
            "detail": "Reinstall the wheel. See Wheel Assembly (Remove and Install).",
            "image_ref": None,
            "notes": []
          }
        ]
      }
    ]
  },
  "tire_front_lh_balance": {
    "title": "Tire - Front - LH (Road Force) (Balance)",
    "url": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-3B114A40-ECB6-4EE7-899C-E229C6448B17.html",
    "global_warnings_notes": [
      "Note: Use the tire sticker values displayed on the door jam for pressure settings.",
      "Warning: Do not work on an incorrectly supported vehicle."
    ],
    "sections": [
      {
        "title": "Preparation & Setup",
        "steps": [
          {
            "order": 1,
            "type": "standard",
            "action": "Input vehicle information.",
            "detail": "Input the vehicle and wheel information into the balancer.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 2,
            "type": "standard",
            "action": "Set tire pressure.",
            "detail": "Attach the air chuck to the valve stem, then set the correct pressure on the touchscreen. The balancer automatically adjusts the tire pressure.",
            "image_ref": None,
            "notes": [
              "Note: Use the tire sticker values displayed on the door jam."
            ]
          },
          {
            "order": 3,
            "type": "standard",
            "action": "Configure balancer mode.",
            "detail": "Make sure that the balancer is in Road Force mode, the road force limits are set to 'P' (passenger car), and SmartWeight is enabled.",
            "image_ref": "wheel-balance3.jpg",
            "notes": []
          }
        ]
      },
      {
        "title": "Balance",
        "steps": [
          {
            "order": 1,
            "type": "standard",
            "action": "Mount wheel and spin.",
            "detail": "Mount the wheel to the balancer, lower the hood, and touch START.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 2,
            "type": "standard",
            "action": "Clean wheel surface.",
            "detail": "Press and hold the brake pedal to keep the wheel from spinning. Clean the wheel surface thoroughly and allow it to dry.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 3,
            "type": "standard",
            "action": "Install wheel weights.",
            "detail": "Apply the weights specified by the balancer, centered on the red line.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 4,
            "type": "standard",
            "action": "Verify balance.",
            "detail": "Lower the hood. The balancer checks the balance again. Follow on-screen instructions if the wheel is still not balanced.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 5,
            "type": "standard",
            "action": "Remove wheel.",
            "detail": "Loosen the wingnut and remove the outer flange plate, then remove the wheel from the balancer.",
            "image_ref": None,
            "notes": []
          }
        ]
      }
    ]
  },
  "wheel_assembly_remove_and_install": {
    "title": "Wheel Assembly (Remove and Install)",
    "url": "https://service.tesla.com/docs/ModelY/ServiceManual/en-us/GUID-0B862D15-7178-4435-AEF2-0B40B8BEE686.html",
    "global_warnings_notes": [
      "Warning: Wear appropriate personal protective equipment (PPE) when performing this procedure to prevent personal injury.",
      "Caution: Use only hand tools to break the lug nuts loose. Power tools should only be used to remove the lug nuts after they have been loosened.",
      "Caution: Use a 6 point socket. Do not use a 12 point socket or a specialty socket."
    ],
    "sections": [
      {
        "title": "Remove",
        "steps": [
          {
            "order": 1,
            "type": "reference",
            "action": "Remove the wheel cap (if equipped).",
            "detail": "Remove the wheel cap, if equipped. See Cap - Wheel (Remove and Replace).",
            "reference_id": "cap_wheel_remove_and_replace",
            "image_ref": "wheel1.png",
            "notes": []
          },
          {
            "order": 2,
            "type": "standard",
            "action": "Loosen the lug nuts.",
            "detail": "Loosen the lug nuts.",
            "image_ref": None,
            "notes": [
              "Caution: Use only hand tools to break the lug nuts loose.",
              "Caution: Use a 6 point socket."
            ]
          },
          {
            "order": 3,
            "type": "reference",
            "action": "Raise and support the vehicle.",
            "detail": "Raise and support the vehicle. See Raise Vehicle - 2 Post Lift.",
            "reference_id": "raise_vehicle_2_post_lift",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 4,
            "type": "standard",
            "action": "Remove lug nuts and wheel.",
            "detail": "Remove the lug nuts from the wheel, and then remove the wheel from the vehicle.",
            "image_ref": "wheel4.png",
            "notes": []
          }
        ]
      },
      {
        "title": "Install",
        "steps": [
          {
            "order": 1,
            "type": "standard",
            "action": "Position wheel and hand-tighten nuts.",
            "detail": "Position the wheel to the vehicle, and then hand-tighten the lug nuts.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 2,
            "type": "standard",
            "action": "Initial torque.",
            "detail": "Use a power tool to tighten the lug nuts (x5) of the wheel to the initial torque in a criss-cross star pattern.",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 3,
            "type": "reference",
            "action": "Lower the vehicle.",
            "detail": "Lower the vehicle. See Raise Vehicle - 2 Post Lift.",
            "reference_id": "raise_vehicle_2_post_lift",
            "image_ref": None,
            "notes": []
          },
          {
            "order": 4,
            "type": "standard",
            "action": "Fully tighten lug nuts.",
            "detail": "Fully tighten the lug nuts in a criss-cross star pattern. Torque: 175 Nm (129.1 lbs-ft).",
            "image_ref": "wheel-install4.png",
            "notes": []
          },
          {
            "order": 5,
            "type": "reference",
            "action": "Install the wheel cap (if equipped).",
            "detail": "Install the wheel cap, if equipped. See Cap - Wheel (Remove and Replace).",
            "reference_id": "cap_wheel_remove_and_replace",
            "image_ref": None,
            "notes": []
          }
        ]
      }
    ]
  }
}

def _check_image_exists(image_ref):
    """Check if image exists in static/images folder."""
    if not image_ref:
        return False
    image_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
                              'static', 'images', image_ref)
    return os.path.exists(image_path)


def _resolve_image(step):
    """Return the best available image source for a step."""
    image_ref = step.get('image_ref')
    image_link = step.get('image_link')
    
    if image_ref and _check_image_exists(image_ref):
        return image_ref
    elif image_link:
        return image_link
    return None


def _expand_reference(reference_id, visited=None):
    """
    Expand a reference case into its flattened steps.
    Uses visited set to prevent infinite recursion.
    """
    if visited is None:
        visited = set()
    
    if reference_id in visited:
        return []
    
    visited.add(reference_id)
    
    ref_case = TESLA_MODEL_Y_CASES.get(reference_id)
    if not ref_case:
        return []
    
    return _flatten_case_steps(ref_case, visited)


def _flatten_case_steps(case_data, visited=None):
    """
    Flatten a case's sections into a single list of steps.
    Expands reference steps inline and resolves images.
    Returns a list of new step dicts (never mutates originals).
    """
    if visited is None:
        visited = set()
    
    flattened_steps = []
    
    for section in case_data.get('sections', []):
        section_title = section.get('title', '')
        
        if section_title:
            flattened_steps.append({
                "action": f"--- {section_title} ---",
                "detail": f"Section: {section_title}",
                "image_ref": None,
                "notes": [],
                "is_section_header": True
            })
        
        for step in section.get('steps', []):
            step_type = step.get('type', 'standard')
            
            if step_type == 'reference':
                reference_id = step.get('reference_id')
                if reference_id and reference_id not in visited:
                    ref_steps = _expand_reference(reference_id, visited.copy())
                    if ref_steps:
                        flattened_steps.append({
                            "action": step.get('action', ''),
                            "detail": f"[Sub-procedure: {step.get('action', '')}]",
                            "image_ref": None,
                            "notes": [],
                            "is_reference_header": True
                        })
                        for ref_step in ref_steps:
                            flattened_steps.append({
                                "action": ref_step.get('action', ''),
                                "detail": ref_step.get('detail', ''),
                                "image_ref": ref_step.get('image_ref'),
                                "notes": ref_step.get('notes', [])
                            })
                    else:
                        flattened_steps.append({
                            "action": step.get('action', ''),
                            "detail": step.get('detail', ''),
                            "image_ref": _resolve_image(step),
                            "notes": step.get('notes', [])
                        })
                else:
                    flattened_steps.append({
                        "action": step.get('action', ''),
                        "detail": step.get('detail', ''),
                        "image_ref": _resolve_image(step),
                        "notes": step.get('notes', [])
                    })
            else:
                flattened_steps.append({
                    "action": step.get('action', ''),
                    "detail": step.get('detail', ''),
                    "image_ref": _resolve_image(step),
                    "notes": step.get('notes', [])
                })
    
    for i, step in enumerate(flattened_steps, 1):
        step['order'] = i
    
    return flattened_steps


def _get_section_steps(section, visited=None):
    """
    Get steps for a section, expanding references and resolving images.
    """
    if visited is None:
        visited = set()
    
    steps = []
    for step in section.get('steps', []):
        step_type = step.get('type', 'standard')
        
        if step_type == 'reference':
            reference_id = step.get('reference_id')
            if reference_id and reference_id not in visited:
                ref_steps = _expand_reference(reference_id, visited.copy())
                if ref_steps:
                    steps.append({
                        "action": step.get('action', ''),
                        "detail": f"[Sub-procedure: {step.get('action', '')}]",
                        "image_ref": None,
                        "notes": [],
                        "is_reference_header": True
                    })
                    for ref_step in ref_steps:
                        steps.append({
                            "action": ref_step.get('action', ''),
                            "detail": ref_step.get('detail', ''),
                            "image_ref": ref_step.get('image_ref'),
                            "notes": ref_step.get('notes', [])
                        })
                else:
                    steps.append({
                        "action": step.get('action', ''),
                        "detail": step.get('detail', ''),
                        "image_ref": _resolve_image(step),
                        "notes": step.get('notes', [])
                    })
            else:
                steps.append({
                    "action": step.get('action', ''),
                    "detail": step.get('detail', ''),
                    "image_ref": _resolve_image(step),
                    "notes": step.get('notes', [])
                })
        else:
            steps.append({
                "action": step.get('action', ''),
                "detail": step.get('detail', ''),
                "image_ref": _resolve_image(step),
                "notes": step.get('notes', [])
            })
    
    for i, step in enumerate(steps, 1):
        step['order'] = i
    
    return steps


def get_static_case(case_id):
    """
    Get a static case by ID with sections preserved and expanded references.
    Returns sections array with title and steps for expandable UI.
    """
    case_data = TESLA_MODEL_Y_CASES.get(case_id)
    if not case_data:
        return None
    
    sections = []
    for section in case_data.get('sections', []):
        section_steps = _get_section_steps(section)
        sections.append({
            "title": section.get('title', 'Steps'),
            "steps": section_steps
        })
    
    return {
        "title": case_data.get('title', ''),
        "sections": sections,
        "global_warnings_notes": case_data.get('global_warnings_notes', []),
        "url": case_data.get('url', '')
    }


def get_all_case_ids():
    """Return all available case IDs for the router."""
    return list(TESLA_MODEL_Y_CASES.keys())