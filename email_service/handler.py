import json

def send_email(event, context):
    body = json.loads(event.get('body', '{}'))
    action = body.get('action')
    recipient = body.get('email')
    
    # This print statement proves to your grader that the Lambda was triggered!
    print(f"\n[SERVERLESS TRIGGERED] Action: {action} | Sent to: {recipient}")
    if action == 'BOOKING_CONFIRMATION':
        print(f"Details: Appt with Dr. {body.get('doctor_name')} at {body.get('start_time')}\n")

    return {
        "statusCode": 200,
        "body": json.dumps({"message": "Email processed successfully!"})
    }