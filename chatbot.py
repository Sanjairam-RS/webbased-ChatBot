import ollama
def chatwithLLama( user_prompt):
    messages = [  {"role": "system" , "content": "you are a personal assistant "}
                
    ]

    while True :
        
        if user_prompt.strip().lower() == 'q':
            break
        else:
            try :
                messages.append({"role" : "user","content": user_prompt})
                response = ollama.chat( model = "Llama3.2",messages= messages)
                model_response = response['message']['content']
                return model_response

                messages.append({"role": "assistant" , 'content' : model_response})
            except Exception as err :

                print(err)

