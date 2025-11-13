
//0 = local; 1 = server
var env = 0;

if (env == 0) {
	var ChatURL="http://localhost:5002/ai/chat";
	var deleteURL="http://localhost:5002/ai/deletebot";
	var botURL="http://localhost:5002/ai/bots";
	var uploadURL="http://localhost:5002/ai/upload";
	var signupURL="http://localhost:5002/ai/signup";
	var resetURL="http://localhost:5002/ai/reset";
	var signinURL="http://localhost:5002/ai/signin";
}

if (env == 1) {
	var ChatURL="https://cogxta.ai/ai/chat";
	var deleteURL="https://cogxta.ai/ai/deletebot";
	var botURL="https://cogxta.ai/ai/bots";
	var uploadURL="https://cogxta.ai/ai/upload";
	var signupURL="https://cogxta.ai/ai/signup";
	var resetURL="https://cogxta.ai/ai/reset";
	var signinURL="https://cogxta.ai/ai/signin";
	
}

var User_id=document.getElementById("user_mail").innerHTML;
var Chat_Bot_Name = "test";
