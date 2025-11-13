/**
 * 
 */

function randomString(length, chars) {
    var result = '';
    for (var i = length; i > 0; --i) result += chars[Math.floor(Math.random() * chars.length)];
    return result;
}


function get_sessionid(){
	length = 16;
	chars = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ';
	var rString = randomString(length, chars);

	var currentdate = new Date(); 
	var sessionid = rString + "_" + currentdate.getDate() + ""
					+ (currentdate.getMonth()+1)  + "" 
					+ currentdate.getFullYear() + ""  
					+ currentdate.getHours() + ""  
					+ currentdate.getMinutes() + "" 
					+ currentdate.getSeconds();
	
	//alert(sessionid);
	return sessionid;
}

var sessionId = get_sessionid();


       	var fileName=null;

       	/*code for SearchBot to be appear*/
		function fnSearchBot(){
			$('#sidebar_secondary_Search_result').show();
		} 
		
		function fnSearchBotDialog(){
			$('#sidebar_secondary_Search_result1').show();
		} 

		function fnSearchBotHide(){
			$('#sidebar_secondary_Search_result').hide();
		}
		
		function fnSearchBotHideDialog(){
			$('#sidebar_secondary_Search_result1').hide();
		} 
		/*code end for SearchBot*/


	function showConfigurationDetals(elem,doc){
    		if( elem.checked ){
    			$('#configurationId').val(doc);
    			$('#configurationHeaderid').text(doc+ " - Knowledge Bot training");
    			$('#traningSectionId').show();
    		}
    		 
    	}
	function validateFeedbackForSubmit(){
		fnChatbotMsgResp();
	}

	function addZero(i) {
			if (i < 10) i = "0" + i;
		return i;
	}
	
	// NS: Primarily to remove <br> from the right end of the Bot responses
	function trimRight(strIn, strTrim)
	{
		var strOut = strIn;
		
		// console.log("1. strOut = " + strOut);
		
		if (strIn.lastIndexOf(strTrim) != -1)
		{
			var regexFind = new RegExp(strTrim, "g");
			strOut = strIn.replace(regexFind, "|");
			strOut = strOut.replace(/\s+$/, "");
			strOut = strOut.replace(/[|]+$/, "");
			strOut = strOut.replace(/[|]/g, "<br>");
		}
		
		// console.log("2. strOut = " + strOut);
		
		return strOut;
	}

	
		function correction(){
			document.getElementById('sendMsgId').value = "correction";
			fnChatbotMsgResp();
		}	

		function cancelling(){
			document.getElementById('sendMsgId').value = "cancel";
			fnChatbotMsgResp();
		}	

       	
    	function fnChatbotMsgResp(){
			console.log("inside fnChatbotMsgResp!!!")
    	    var varchatBotJsonObj = {};
    	    var chatMsg = document.getElementById('sendMsgId').value;
			//alert(chatMsg);
			console.log("chatMsg::"+chatMsg);
			if(chatMsg!=null && chatMsg!=''){
    		varchatBotJsonObj['chatReqDesc'] = chatMsg;
    		var d1 = new Date();
    		var requestListContent ='';
    		requestListContent ='<div class="chat_message_wrapper chat_message_right">';
    				//requestListContent +='<div class="chat_user_avatar">';
    					//requestListContent +='<img src="'+varcogxtaAIPortalContextPath+'/img/user1.png"  alt="chatbot" class="md-user-image"/>';
    				//requestListContent +='</div>'
    				requestListContent +='<ul class="chat_message list-unstyled m-0 p-0">';
    					requestListContent +='<li class="d-flex mb-3"><div class="me-3 user d-flex align-items-center justify-content-center">'+getUserName()+'</div>';
    						requestListContent +='<div class="msgbox"><div class="msg">'+document.getElementById('sendMsgId').value+'</div>';
    						requestListContent +='<div class="chat_message_time"><i class="fa fa-clock me-1 text-info"></i>'+d1.getHours()+':'+d1.getMinutes()+'</div></div>';
    					requestListContent +='</li>';
    				requestListContent +='</ul>';
    		  requestListContent +='</div>';
    	           
      		//$('#sendMsgId').val('');

    		//var chatBot = $('#dsBotSelectorId').val();
    
    	 $('#chatListId').append(requestListContent);
    		$('#sendMsgId').val('');
			var objDiv = document.getElementById("mainBody");
			objDiv.scrollTop = objDiv.scrollHeight;
    		
    		/*	varchatBotJsonObj['chatType'] = chatBot;
    		gsdMainErrorMsg = 'Error Occured While communicating with '+chatBot+'.';
    		var strJSON = JSON.stringify(varchatBotJsonObj);
    	    var strJSON = JSON.stringify(varchatBotJsonObj);
    		fnCommonDoAjaxForGet(varcogxtaAIPortalContextPath+"/pages/docSearchWithChat", strJSON, "fnChatbotSuccess","fnCmnErrorMsgFunction"); */
							
			// custom_context = document.getElementById("ctx").value;
			var sourceArr = '';
			$.each($("input[name='sources[]']:checked"), function() {
				sourceArr = sourceArr + '|' + $(this).val();
				// sourceArr.push($(this).val())
			})
			var test = {};
					// test["query"]= chatMsg + "<context>" + custom_context;
					
					test["query"]= chatMsg;
					var User_id = document.getElementById("user_mail").innerHTML;
					// alert(User_id);
					test["userid"]= User_id;
					test["bot_name"]= Chat_Bot_Name;
					test["sessionid"]= sessionId;
					test["gender"]="both"
					test["sources"]= sourceArr;
					test["api_handler_id"]= 0;
					var strJson = JSON.stringify(test);
					 console.log("strJson::"+strJson);
				//alert(strJson); 
				fnCommonDoAjaxForGet(ChatURL,strJson, "fnChatbotSuccess","fnCmnErrorMsgFunction");
				$('#sendMsgId').focus();
								
			
			}else{
				console.log("Msg is empty");
			}
    	}
    	
    	function functionCurrentTImeMillis() {
    		  var d = new Date();
    		  sessionId = d.getTime();
    		  
    		}
    	
    	function fnChatbotMsgDialogResp(){
    		console.log("fnChatbotMsgDialogResp");
    	    var varchatBotJsonObj = {};
    	    var chatMsg = document.getElementById('sendDialogMsgId').value;
    		varchatBotJsonObj['query'] = chatMsg;
    		var d1 = new Date();
    		
    		var requestListContent ='<div class="chat_message_wrapper chat_message_right">';
    				//requestListContent +='<div class="chat_user_avatar">';
    					//requestListContent +='<img src="'+varcogxtaAIPortalContextPath+'/img/user1.png"  alt="chatbot" class="md-user-image"/>';
    				//requestListContent +='</div>'
    				requestListContent +='<ul class="chat_message list-unstyled m-0 p-0">';
					requestListContent +='<li class="d-flex mb-3"><div class="me-3 user d-flex align-items-center justify-content-center">G</div>';
    						requestListContent +='<div class="msgbox"><div class="msg">'+document.getElementById('sendDialogMsgId').value+'</div>';
    						requestListContent +='<div class="chat_message_time"><i class="fa fa-clock me-1 text-info"></i>'+d1.getHours()+':'+d1.getMinutes()+'</div></div>';
    					requestListContent +='</li>';
    				requestListContent +='</ul>';
    		  requestListContent +='</div>';
    	           
      		//$('#sendMsgId').val('');

    		var chatBot = $('#chatListId').val();
    		// var chatBot = $('#dsBotSelectorDialogId').val();
    
    		$('#chatDialogListId').append(requestListContent);
    		$('#sendDialogMsgId').val('');
    		
    		varchatBotJsonObj['lang'] = "en";
    		varchatBotJsonObj['timezone'] = "America/New_York";
    		varchatBotJsonObj['sessionId'] = sessionId;
    		//varchatBotJsonObj['query'] = chatBot;
    		gsdMainErrorMsg = 'Error Occured While communicating with '+chatBot+'.';
    		
    	    var strJSON = JSON.stringify(varchatBotJsonObj);
    	    doImageTrainForHomeDepot(strJSON);
    		fnCommonDoAjaxForGet(varcogxtaAIPortalContextPath+"/pages/docSearchWithChatDialog", strJSON, "fnChatbotDialogSuccess","fnCmnErrorDialogMsgFunction");
    	}
    	

       	function fnChatbotDialogSuccess(data){
    		if(data!=null){
    			
    			var docSearchResp = data['status'];
    			var errorType = docSearchResp['errorType'];
    			//console.log("docSearchResp for Dialog"+errorType);
    			var code = docSearchResp['code'];
				//console.log("code::"+code);
    			
    			if('undefined' == errorType ||  errorType ==null || errorType == 'Failure' ){
    				appendToChatDialog("Something went wrong over dialog services");
    			}else{
    				// NS: Since the chat over the original query can extend to multiple queries and responses, rely on query string returned by Engine when displaying results.
        			var ai_response = data['result'];
        			//console.log("ai_response1::"+JSON.stringify(ai_response));
        			//var ai_response1 = JSON.parse(ai_response);
        			console.log("ai_response:"+JSON.stringify(ai_response));
    				var fulfillment = ai_response['fulfillment'];
					
					
				/*			
				var fulfillments='{"speech": "I am your Chatbot Assistant. I can help you file a claim.Type \\"File a Claim\\" to start the process with me.Alternatively you may use anyof the options below: @@Option 1:phone\'s Virtual Assistant.$$$1.Use your phone\'s Virtual Assistant and activate the Insurance ABC app .$$$2. Say \\"I want to file a claim\\".$$$3. The system will guide you through the next steps.$$$@@Option 2:Call Centre.$$$Dial our Call Centrenumber \\"xyz\\" and a Claims Specialist will guide you through an easy 5-step process to file your claim .$$$@@Option3:website.$$$1. Login to our website \\"www...\\".$$$2. Go to our \\"File a Claim\\" section .$$$3. Enter details of the incident .$$$4. A claims number will be provided to you instantly,.$$$@@","displayText": "Welcome to FNOL Insurance Support. How may I help you!", "messages": [{"type": 0,"speech": "Welcome to FNOL Insurance Support. How may I help you!"}]}';
				var fulfillment = JSON.parse(fulfillments);
						*/
    				console.log("fulfillment::"+JSON.stringify(fulfillment));
					
    	            // When Chat and Search results are returned
    	    		if (code == 200)
    				{
    	    			//console.log("Chatbot and SearchBot Both available");
    				    imageHiding();
    					//fnSearchBotDialog();
    					removeContentFromSearchPanelDialog();	
    					//searchBotDataToShow(ai_response1, 's');
    						
    					// console.log("filteredJsonLength = " + filteredJsonLength);
    					// NS: Show filtered results
    					chatBotDataToShowDialog(fulfillment);
    					//$("#SerchViewHeadLineDialog").text("Below is the Search Result for ");
    						
    					// NS: Use the query from the Engine response
    					/*if (queryLength != 0)
    						document.getElementById("searchQuery").innerHTML = strQuery;
    					else
    						document.getElementById("searchQuery").innerHTML = 'your Query'; // Rare
*/    							
    	    		}
    	    		// for chatbot
    	    		else if (code != 200)
    				{
    					// alert("Chatbot");
    					removeContentFromSearchPanel();
    					fnSearchBotHide();
    					imageVisible();
    					chatBotDataToShow(ai_response1);
    					// update the Search Panel Headline
    					// document.getElementById("SerchViewHeadLine").innerHTML="No Result found for ";
    					$("#SerchViewHeadLine").text("No Result found for ");
    	    		}
    	    		// for searchbot (shouldn't end up here for most cases, handling it just in case!)
    	    		else
    				{
    	    			// alert("searchBot!");
    					$("#SerchViewHeadLine").text("No Result found ");
    					appendToChatDialog("Unable to process the query! Please try again.");
    	    		}
    	    		// code End for Identification of response
    	    		}
    			}
    	}
       	
    	function fnCmnErrorDialogMsgFunction(){
    		var d1 = new Date();
    		var chatListContent ='<div class="chat_message_wrapper">';
			/*chatListContent +='<div class="chat_user_avatar">';
				chatListContent +='<img src="'+varcogxtaAIPortalContextPath+'/img/chatbot.png"  alt="chatbot" class="md-user-image"/>';
			chatListContent +='</div>'*/
			chatListContent +='<ul class="chat_message list-unstyled m-0 p-0">';
			chatListContent +='<li class="d-flex mb-3">';
					chatListContent +='<div class="msgbox bg-white"><div class="msg">I am facing some memory issues. Trying to troubleshoot it myself, please try later.<div>';
						chatListContent +='<div class="chat_message_time"><i class="fa fa-clock me-1 text-info"></i>'+d1.getHours()+':'+d1.getMinutes()+'</div>';
					chatListContent +='</div>';
				chatListContent +='</li>';
			chatListContent +='</ul>';
		chatListContent +='</div>';
		
		$('#chatListId').append(chatListContent);
		// $('#chatDialogListId').append(chatListContent);
		var objDiv = document.getElementById("mainBodyDialog");
		objDiv.scrollTop = objDiv.scrollHeight;
		
    	}

    	function fnCmnErrorMsgFunction(data){
    		var d1 = new Date();
    		var chatListContent ='<div class="chat_message_wrapper">';
			/*chatListContent +='<div class="chat_user_avatar">';
				chatListContent +='<img src="img/chatbot.png"  alt="chatbot" class="md-user-image"/>';
			chatListContent +='</div>'*/
			chatListContent +='<ul class="chat_message list-unstyled m-0 p-0">';
			chatListContent +='<li class="d-flex mb-3">';
					chatListContent +='<div class="msgbox bg-white"><div class="msg">I am facing connection issues. Trying to troubleshoot it myself, please try later.</div>';
						chatListContent +='<div class="chat_message_time"><i class="fa fa-clock me-1 text-info"></i>'+d1.getHours()+':'+d1.getMinutes()+'</div>';
					chatListContent +='</div>';
				chatListContent +='</li>';
			chatListContent +='</ul>';
		chatListContent +='</div>';
		
		$('#chatListId').append(chatListContent);
		var objDiv = document.getElementById("mainBody");
		objDiv.scrollTop = objDiv.scrollHeight;
		
    	}
    	
		var sessionid = "";
    	function fnChatbotSuccess(data, ChatURL, strJson){
    		if(data!=null){
    			
    		//	var docSearchResp = data['chatResDesc'];
    		//	docSearchResp = JSON.parse(docSearchResp);
    			
    			    			
    				//docSearchResp = JSON.parse(docSearchResp);
    			console.log("docSearchResp"+JSON.stringify(data));
    			
    			if('undefined' == data &&  data ==null){
    				appendToChat("I am unable to link with data services. Please try later. Meanwhile, I will alert my administrators.");
    			}else{
    				// NS: Since the chat over the original query can extend to multiple queries and responses, rely on query string returned by Engine when displaying results.
    				//var respBody = docSearchResp['ResponseBody'];
					var respBody = data;
        			//respBody = JSON.parse(respBody);
        			var ai_response1 = respBody['ai_response'];
    				
    				var strQuery = ai_response1['query'];
    				var queryLength = strQuery.length; 
    							
    	    		var chatList=ai_response1['chat'];
    	    		var searchJson=ai_response1['search'];
					
					sessionid=ai_response1['sessionid'];
    							
    				var filteredJson = ai_response1['filtered'];
    				
    				var ffData =  ai_response1['ff_data'];
    				console.log("ffData::"+ffData);
    				console.log("ffData::"+ffData['Type']);
					
    				// if(ffData['Type'] == 'url'){
						// window.open(ffData['Input']);
    				// 	// var botOpsModel = {};
    				// 	// console.log("Input::"+ffData['Input']);
    				// 	// botOpsModel['serverPath']=ffData['Input'];
    				// 	// var strJson = JSON.stringify(botOpsModel);
    				// 	// console.log("strJson::"+strJson);
    				// 	//fnCommonDoAjaxForGet(varcogxtaAIPortalContextPath+"/pages/getrichcontentfile", strJson, "getrichcontentfileSuccess");
    				// }
    				
    				
    				var filteredJsonLength=Object.keys(filteredJson).length;

    	    		var chatListLength=chatList.length;

    	    		var searchJsonLength=Object.keys(searchJson).length;

    	            // When Chat and Search results are returned
    	    		if (chatListLength != 0 && searchJsonLength != 0)
    				{
    				// alert("Chatbot and SearchBot Both available");
    	    			//if(str.includes("world");)
						
						chatBotDataToShow(ai_response1);

    				   // imageHiding();
    					fnSearchBot();
    					removeContentFromSearchPanel();	
    					searchBotDataToShow(ai_response1, 's');
    						
    					// console.log("filteredJsonLength = " + filteredJsonLength);
    						
    					// NS: Show filtered results
    					if (filteredJsonLength != 0)
    					{
    						g_ai_response = ai_response1; 
    						$('#chatDescriptionId').append('<br/><a id="ShowMore"  onclick=showMore() style="cursor: pointer;color:blue;font-size: 14px; font-style: italic;">Show more...</a>');
    					}
    					
    							
    	    		}
    	    		// for chatbot
    	    		else if (chatListLength != 0)
    				{
    					// alert("Chatbot");
    					removeContentFromSearchPanel();
    					fnSearchBotHide();
    					//imageVisible();
    					chatBotDataToShow(ai_response1);
    					// update the Search Panel Headline
    					// document.getElementById("SerchViewHeadLine").innerHTML="No Result found for ";
    					//$("#SerchViewHeadLine").text("No Result found for ");
						// if (ai_response1["api_handler_id"]==1){
						// 	var resJson = JSON.parse(strJson);
						// 	resJson["api_handler_id"]=1;
						// 	var strJson = JSON.stringify(resJson);
						// 	// alert(strJson);
						// 	fnCommonDoAjaxForGet(ChatURL,strJson, "fnChatbotSuccess","fnCmnErrorMsgFunction");
						// }
						if (ai_response1["api_handler_id"] == 1) {

							var resJson = JSON.parse(strJson);
							resJson["api_handler_id"] = 1;
							var updatedJson = JSON.stringify(resJson);
						
							fnCommonDoAjaxForGet(ChatURL, updatedJson, "fnChatbotSuccess", "fnCmnErrorMsgFunction");
						
						} else if (ai_response1["api_handler_id"] == 3) {
						
							var resJson = JSON.parse(strJson);
							resJson["api_handler_id"] = 3;  // Set the api_handler_id to 3 for this case
							var updatedJson = JSON.stringify(resJson);
						
							fnCommonDoAjaxForGet(ChatURL, updatedJson, "fnChatbotSuccess", "fnCmnErrorMsgFunction");
						
						} else {
							console.log("Unknown api_handler_id: " + ai_response1["api_handler_id"]);
						}
						
    	    		}
    	    		// for searchbot (shouldn't end up here for most cases, handling it just in case!)

    	    		else
    				{
    	    			// alert("searchBot!");
    					//$("#SerchViewHeadLine").text("No Result found ");
    					appendToChat("Unable to process the query! Intent classification failed.");
    	    		}
    	    		// code End for Identification of response
    	    		}
    			}
    			
    		
    	}
    	
    	function getrichcontentfileSuccess(data){
    		console.log(data.restorePointDomain);
    		
    		var response=data.restorePointDomain;
    		
    		var img = '<iframe src="'+response+'"></iframe>';
    		
    		$('#chatDescriptionId').append(img);
    		
    		$('.searchResultsDiv').show();
    		
    		$('#SerchViewHeadLine').val('');
    		

    		
    	}
    
    	
    	
    	function removeContentFromSearchPanel(){
			$("#chatDescriptionId").empty();
}
    	
    	function removeContentFromSearchPanelDialog(){
			$("#chatDescriptionIdDialog").empty();
}

	function showMore() {
	var ai_response = g_ai_response;

	// NS: If "Show more..." was clicked, repopulate Search pane for Search
	// results + Filtered results
	if (ai_response != null && ai_response != "") {
		removeContentFromSearchPanel();
		searchBotDataToShow(ai_response, 's');
		searchBotDataToShow(ai_response, 'f');

		ai_response = "";
	}
}

// function for showing the result on chatBot UI

function chatBotDataToShow(jsonData) {
	var resBody = jsonData['chat'];
	
	var mdata = jsonData['meta_data'];
	
	var controlid = mdata['control_id'];
	
	console.log("printing mdata_id::"+ controlid);
	var options =  jsonData['options'];
		
		var optionsLenghth=options.length;
		
		console.log("chat"+options);
		
		//console.log("optionsLenghth chatb"+optionsLenghth);
		
		if(options==null || options=="" || optionsLenghth==0 )
		{
	// console.log("resBody >>> "+JSON.stringify(resBody));
	var htmlContent = "";
	for (var i = 0; i < resBody.length; i++) {
		// var outputData = resBody['outputData'];
		// var regexBR = new RegExp("<br>+$");
		// resBody[i]=resBody[i] + '<br><br>';

		var tempAfterUnwantedSymbolRemoval = trimRight(resBody[i].replace(":)","").replace(":(", "").replace("/cogxtaVA/", ""), "<br>");
		
		//tempAfterUnwantedSymbolRemoval = tempAfterUnwantedSymbolRemoval.replace("\"","")
		// htmlContent=htmlContent.concat('<font color=#0000ee>' +
		// tempAfterUnwantedSymbolRemoval + '</font><br/>');
		htmlContent = htmlContent.concat(tempAfterUnwantedSymbolRemoval	+ '<br/>');
		// console.log("htmlContent >>> "+htmlContent);
	}

	appendToChat(htmlContent);
	
}else{
			
			var htmlContent = "";
			for (var i = 0; i < resBody.length; i++) {
				var tempAfterUnwantedSymbolRemoval = trimRight(resBody[i].replace(":)","").replace(":(", ""), "<br>");
				
				htmlContent = htmlContent.concat(tempAfterUnwantedSymbolRemoval+ '<br/>');
				
			}
			
			if(controlid == "m")
			{
				
				htmlContent+="<form id='check'>";
				for (var j = 0; j < options.length; j++) {
					
					
					htmlContent+="<input type='checkbox' name ='chk' class='checkbox' value='"+options[j]+"'>"+options[j]+"</input><br>";
					
					}
				htmlContent+="<button type='button' class='btn btn-primary' onclick='addcheckedTochat()' style='margin-top: 3px; font-size: 14px;background-color: #3694ab!important;'>Submit</button></form>";
				
					appendToChat(htmlContent);
			}
			else
			{
				for (var j = 0; j < options.length; j++) {
					
					htmlContent+="<button type='button' class='btn btn-primary' onclick='addTochat(this)' style='margin-top: 3px; font-size: 14px;background-color: #3694ab!important;'>"+options[j]+"</button>&nbsp;&nbsp;";
					
					}
				
					appendToChat(htmlContent);
			}
					
		
		}
}




	function addTochatDialog(obj){
		
		
		var clickedText = $(obj).text();
		
		$('#sendDialogMsgId').val(clickedText);
		 fnChatbotMsgDialogResp();	
		
	}
	
	function fnuploadsuccess(){
		console.log("Success!!!")
		document.getElementById("training-status").innerHTML = "Training Completed Successfully"
	}
	function fnuploaderror(){
		console.log("Error!!!")
	}

	function addTochat(obj){
		
		
		var clickedText = $(obj).text();
		
		$('#sendMsgId').val(clickedText);
		 fnChatbotMsgResp();	
		
	}
	

	function addcheckedTochat(){
		// document.getElementById('cb1').checked = true; //keep trained schema checked after submission
		var checkeditems = document.getElementsByName('chk');

		var selected=[];
		var selected_txt="";
		console.log("before reset selected::"+selected.toString());
		for (var i=0; i<checkeditems.length;i++){
			if(checkeditems[i].type=='checkbox' && checkeditems[i].checked==true)
				selected.push(checkeditems[i].value);
		}
		for (var i=0; i<selected.length;i++){
			selected_txt+=selected[i]+";";
		}
		$('#sendMsgId').val(selected_txt);
		$('input:checkbox').removeAttr('checked');
		console.log("after reset selected::"+selected_txt);
		fnChatbotMsgResp();
		
	}
function chatBotDataToShowDialog_old(jsonData) {
	//console.log("inside chatBotDataToShowDialog"+jsonData);
	var resBody = jsonData['speech'];
	var htmlContent = "";
	//console.log("resBody >>> "+resBody);
	if(resBody != ''){
		
		
		var tempAfterUnwantedSymbolRemoval = trimRight(resBody.replace(":)",
					"").replace(":(", ""), "<br>");
		htmlContent = htmlContent.concat(tempAfterUnwantedSymbolRemoval
					+ '<br/>');
	}else{
		var messages = jsonData['messages'];
		var fnolResp = messages[0];
		var speech = fnolResp['speech'];
		var tempAfterUnwantedSymbolRemoval = trimRight(speech.replace(":)",
					"").replace(":(", ""), "<br>");
		htmlContent = htmlContent.concat(tempAfterUnwantedSymbolRemoval
					+ '<br/>');
	}
	
	appendToChatDialog(htmlContent);
}



function chatBotDataToShowDialog(jsonData) {
	//console.log("inside chatBotDataToShowDialog"+jsonData);
	var resBody = jsonData['speech'];
	var htmlContent = "";
	//console.log("resBody >>> "+resBody);
	if(resBody != ''){
		
		var tempAfterUnwantedSymbolRemoval = trimRight(resBody.replace(":)",
					"").replace(":(", ""), "<br>");
					
					
			//htmlContent = htmlContent.concat(tempAfterUnwantedSymbolRemoval + '<br/>');

			
			var splitResult = tempAfterUnwantedSymbolRemoval.split("@@");
					  var heading=splitResult[0];
					   htmlContent+='<p>'+ heading+'</p></br>';
					for (var i = 1; i < splitResult.length-1; i++) { 
					  var text= splitResult[i];
					   var options = text.split("$$$");
					   htmlContent+='<button  onclick="expandlist();" class="btn btn-primary collapsibleClass"  id="collapsible123" style="margin-top: 3px; font-size: 14px;background-color: #3694ab!important;width:193px; border-color: #3694ab!important;">'+options[0]+'</button>';
					   
						console.log("options::"+options[0]);
						  htmlContent+='<div class="content">';
					   for (var j = 1; j < options.length-1; j++) {
					  // document.getElementById("demo1").innerHTML = res.length;
					  var option=options[j];
					  
					  htmlContent+='<p style="padding: 6px; background-color: #d7dadd; margin-top: 5px;" onclick="addTochatDialog(this)">'+option+'</p>';
		  
					  console.log("option::"+option);
					   
					   }
					     htmlContent+='</div>';
						//console.log("text::"+text);
					}
							
		
		
		//htmlContent = htmlContent.concat(tempAfterUnwantedSymbolRemoval + '<br/>');
					
					
					
					
	}else{
		var messages = jsonData['messages'];
		var fnolResp = messages[0];
		var speech = fnolResp['speech'];
		var tempAfterUnwantedSymbolRemoval = trimRight(speech.replace(":)",
					"").replace(":(", ""), "<br>");
		htmlContent = htmlContent.concat(tempAfterUnwantedSymbolRemoval
					+ '<br/>');
	}
	
	appendToChatDialog(htmlContent);
}




function expandlist(){

var coll = document.getElementsByClassName("collapsibleClass");


for ( var p = 0; p < coll.length; p++) {
  coll[p].addEventListener("click", function() {
   // this.classList.toggle("active");
    var content = this.nextElementSibling;
    if (content.style.display === "block") {
      content.style.display = "none";
    } else {
      content.style.display = "block";
    }
  });
}

}





function appendToChatDialog(htmlContent)
{
	//console.log("appendToChatDialog::"+htmlContent);
	var d1 = new Date();
	
	var chatListContent ='<div class="chat_message_wrapper">';
			/*chatListContent +='<div class="chat_user_avatar">';
				chatListContent +='<img src="'+varcogxtaAIPortalContextPath+'/img/chatbot.png"  alt="chatbot" class="md-user-image"/>';
			chatListContent +='</div>'*/
			chatListContent +='<ul class="chat_message list-unstyled m-0 p-0">';
			chatListContent +='<li class="d-flex mb-3"><img src="static/images/typing.png" width="28px">';
					chatListContent +='<div class="msgbox bg-white"><div class="msg">' + htmlContent+'</div>';
						chatListContent +='<div class="chat_message_time"><i class="fa fa-clock me-1 text-info"></i>' + addZero(d1.getHours()) + ':' + addZero(d1.getMinutes()) + '</div>';
					chatListContent +='</div>';
				chatListContent +='</li>';
			chatListContent +='</ul>';
		chatListContent +='</div>';
	
	var chatBot = $('#chatListId').val();
	// var chatBot = $('#dsBotSelectorDialogId').val();
	
	$('#chatDialogListId').append(chatListContent);
	var objDiv = document.getElementById("mainBodyDialog");
	objDiv.scrollTop = objDiv.scrollHeight;
	gsdMainErrorMsg = 'Error Occured While communicating with '+chatBot+'.';
	// $('#sendMsgId').val('');	
}
    	
    	// Appends Chat Response (portion) to the Chat Window List (called for locally generated messages also)
    	function appendToChat(htmlContent)
    	{
    		var d1 = new Date();
    		
    		var chatListContent ='<div class="chat_message_wrapper">';
    				/*chatListContent +='<div class="chat_user_avatar">';
    					chatListContent +='<img src="img/chatbot.png"  alt="chatbot" class="md-user-image"/>';
    				chatListContent +='</div>'*/
    				chatListContent +='<ul class="chat_message list-unstyled m-0 p-0">';
					chatListContent +='<li class="d-flex align-items-start mb-3"><img src="static/images/typing.png" width="28px">';
					chatListContent +='<div class="msgbox bg-white"><div class="msg">' + htmlContent+'</div>';
					chatListContent +='<div class="chat_message_time"><i class="fa fa-clock me-1 text-info"></i>' + addZero(d1.getHours()) + ':' + addZero(d1.getMinutes());
					chatListContent +='<i class="fa fa-rating fa-thumbs-up ms-3"></i><i class="fa fa-rating fa-thumbs-down ms-2 mt-1"></i></div>';
					chatListContent +='</div>';
				    chatListContent +='</li>';
    				chatListContent +='</ul>';
    			chatListContent +='</div>';
    		
    		var chatBot = $('#dsBotSelectorId').val();
    		
    		$('#chatListId').append(chatListContent);
    		var objDiv = document.getElementById("mainBody");
    		objDiv.scrollTop = objDiv.scrollHeight;
    		gsdMainErrorMsg = 'Error Occured While communicating with '+chatBot+'.';
    		// $('#sendMsgId').val('');	
    	}

    //function for showing the result on searchBot UI
    	function searchBotDataToShow(jsonData, searchType)
    	{
            var listOfFiles =new Array();
            var mapOfFileInfo =new Object();

    		var resBody;
    				
    		// NS: To optimize
    		if (searchType == 'f' || searchType == 'F')
    		{
    			resBody = jsonData['filtered'];
    		}
    		else // default
    		{
    			resBody = jsonData['search'];
    		}
    				
    		//var basePath="C:/cogxta/cogxta-AI/cogxta.services.ai/docsearch/";

        	var basePath="/";

        //	console.log("resBody >>> "+JSON.stringify(resBody));
    		var i=0;
        	for ( var fileKey in resBody) {
        		var pgn=0;
      				if (resBody.hasOwnProperty(fileKey)) {
          				//console.log("numberOfFiles >>> "+fileKey + " = " + resBody[fileKey]);
          				var fileContent=resBody[fileKey];

          				JSON.stringify(fileContent);
    				for ( var fileDatakey in fileContent) {
    							
    					if(fileDatakey=="content"){
    						var pageContent=fileContent[fileDatakey];
    						JSON.stringify(pageContent);
    								
    						for ( var pgCntnt in pageContent) {
    							//	console.log("pageContent >>> "+pgCntnt + " = " + pageContent[pgCntnt]);
    							mapOfFileInfo["pageNumber"+pgn+""]=pgCntnt;
    							mapOfFileInfo["contentFound"+pgn+""]=pageContent[pgCntnt];

    							pgn++;
    						}

    						}
    						else{
    							if(fileDatakey=="path"){
    										
    							// console.log("given path >>> "+fileContent[fileDatakey]);

    							mapOfFileInfo[fileDatakey]=basePath+fileContent[fileDatakey];
    							}
    							else{
    								mapOfFileInfo[fileDatakey]=fileContent[fileDatakey];
    							}
    									
    						}
    					}

      				}
      				mapOfFileInfo["numberOfContentFound"]=pgn;
      				listOfFiles[i]=mapOfFileInfo;
      					  
      				//console.log("First Path >>> "+mapOfFileInfo['score']);
      				mapOfFileInfo=new Object();

      				i++;
        	}

    			var firstMap=listOfFiles[0];
        		var secondMap=listOfFiles[1];
        		
        		var sortedList=listSortingAccordingToScore(listOfFiles);
        		var firstMap=sortedList[0];
        		var secondMap=sortedList[1];

        		for(var index=0;index<sortedList.length;index++){
        			var map=sortedList[index];
        			var path=map['path'];
        			var numberOfContentFound=map['numberOfContentFound'];
        			var pgno1=map['pgno1'];
        			var pgno2=map['pgno2'];
        			var fileName=path.substring(path.lastIndexOf('/')+1, path.length) ;
        			//replacing the space with %20 from filename in path
        			path = 'https://cogxtadata.s3.us-east-2.amazonaws.com/te/pycode/'+fileName;
    				path = path.replace(/\s/g,"%20");
    				target_page = path
					
    				// NS: In case no page number information is returned, simply open the document
    				if (numberOfContentFound < 1)
    				{
    					$('#chatDescriptionId').append('<br><a id="filePath" href="'+target_page+'" style="cursor: pointer;color:blue;font-size: 16px; font-style: italic;" target=_blank>'+fileName+'</a>');
    				    //$('#searchBotDescriptionId').append('<br><a id="filePath" href=# style="cursor: pointer;color:blue;font-size: 16px; font-style: italic;" onclick=opentute("' + path +'")>'+fileName+'</a>');
    				}

    				var allContentToShow = '';

    				for (var cnt = 0; cnt < numberOfContentFound; cnt++)
    				{
    					var pageNumber=map['pageNumber'+cnt+''];
    					var pgContent=map['contentFound'+cnt+''];

    					// NS: Only add the link when on the first page
    					if (cnt == 0)
    					{
    					// NS: Add page number to the path only when it is an integer
    					if (isInt(pageNumber))
    					{
    						$('#chatDescriptionId').append('<br><a id="filePath" href="'+target_page+'" style="cursor: pointer;color:blue;font-size: 16px; font-style: italic;" target=_blank>'+fileName+' ('+pageNumber+')</a>');
    					    //$('#searchBotDescriptionId').append('<br><a id="filePath" href=# style="cursor: pointer;color:blue;font-size: 16px; font-style: italic;" onclick=opentute("' + path +'")>'+fileName+' ('+pageNumber+')</a>');
    					}
    					else
    					{
    						$('#chatDescriptionId').append('<br><a id="filePath" href="'+target_page+'" style="cursor: pointer;color:blue;font-size: 16px; font-style: italic;" target=_blank>'+fileName+'</a>');
    					    //$('#searchBotDescriptionId').append('<br><a id="filePath" href=# style="cursor: pointer;color:blue;font-size: 16px; font-style: italic;" onclick=opentute("' + path +'")>'+fileName+'</a>');
    					}
    				}
    						 
    				//Triming the sentence 
    				// pgContent=trimByWord(pgContent); // NS: Commented trimming of content found within the page

    				allContentToShow+='<font  size="2" color="grey">[Pg-'+pageNumber+']&nbsp;...&nbsp;'+pgContent+'</font><br>&nbsp;';
            		// console.log("PageNumber >>"+cnt+ " "+pageNumber);
    		
    				// cnt = numberOfContentFound; // NS: Temp fix to limit the page numbers
    						}

    				$('#chatDescriptionId').append('<br/>&nbsp;' + allContentToShow);
    				}
    					
    		$('#mainBody_SearchBox').scrollTop(0);
    	}
    	// End of function

    	// Trim Sentence According to number Of words
    	function trimByWord(sentence)
    	{
    		var result = sentence;
    		var resultArray = result.split(" ");

    		if (resultArray.length > 20)
    		{
    			resultArray = resultArray.slice(0, 20);
    			result = resultArray.join(" ")+"...";
    		}

    		return result;
    	}

    	// NS: To check if var is an integer or not
    	function isInt(value)
    	{
    	  return !isNaN(value) && parseInt(Number(value)) == value && !isNaN(parseInt(value, 10));
    	}

    	function listSortingAccordingToScore(listOfFiles)
    	{
    	    var mp1=new Object();
    	    var mp2 = new Object();

    	    for (var i = 0; i < listOfFiles.length; i++)
    	    {
    	        mp1 = listOfFiles[i];
    	        var firstValue=mp1['score'];
    	        for (var j = 0; j < listOfFiles.length; j++)
    	        {
        	        mp2 = listOfFiles[j];
        	        var secondValue=mp2['score'];
        	        if (firstValue > secondValue)
        	        {
                        var temp = listOfFiles[i];
                        listOfFiles[i]=listOfFiles[j];
                        listOfFiles[j]=temp
          
          			}
       			 }
    		}

    	    var sortedList = listOfFiles;
    		return sortedList;
    	}

    	function imageHiding()
    	{
    		//var img = document.getElementById('BotLogo');
        	//img.style.visibility = 'hidden';
    	}

    	function imageVisible()
    	{
    		var img = document.getElementById('BotLogo');
        	img.style.visibility = 'visible';
    	}
		
		
		
		
		

    	function openNewWindowForDoc(path)
    	{
    	    // NS: To Optimize. Call the ML API and pass the filename clicked
    	    // console.log("Path = " + path);
    	
    	    var regex20 = new RegExp("%20", "g");
    	    var fileMid = path.replace(regex20," ");
    	    var fileName = fileMid.substring(fileMid.lastIndexOf('/') + 1, fileMid.length) ;
    	    // console.log(fileName);
    	    var pageAttrLoc = fileName.lastIndexOf("#page=");
    	
    	    if (pageAttrLoc != -1)
    	        fileName = fileName.substring(0, pageAttrLoc);
    	    // console.log(fileName);
    	   // var clickInput = {"fileName":fileName}
            // NS: Use for http
			
			var updatedBotModelJson = {};
       		updatedBotModelJson['fileName'] = fileName;
			var botName =  document.getElementById('dsBotSelectorId').value;
			// console.log("botName::"+botName);
			
			updatedBotModelJson['chatType'] = botName;
       					
			var strJson = JSON.stringify(updatedBotModelJson);
			// console.log("clickInput::"+strJson);
			// console.log("varcogxtaAIPortalContextPath::"+varcogxtaAIPortalContextPath)
    	    fnCommonDoAjaxForGet(varcogxtaAIPortalContextPath+"/pages/registerDocClicks", strJson,  "");
            window.open(varcogxtaAIPortalContextPath+path,fileName,'top=28,left=0,width=740,height=960,resizable=yes'); 
			//uploadAttachment(fileName);
    	
            return false;  
        }
		
	function uploadAttachment() {
			var fileName = document.getElementById("csv_file").value;
    		// console.log("fileName::"+fileName);
			// console.log("sessionid::"+sessionid);
			var botName = "test"
			// console.log("botName::"+botName);
			
			var clickInput = {"document":fileName, "sessionid":sessionid,"bot_name":botName}
			
    		// console.log("strJson::"+clickInput);
    		$.ajax({
    		    url: TrainURL,
    		    type: "POST",
    		    data: clickInput,
    		    dataType: 'json',
    			timeout: 995000,
    			beforeSend: function(xhr) {
    	            xhr.setRequestHeader("Accept", "application/json");
    	            xhr.setRequestHeader("Content-Type", "application/json");
    	        },	
    		    success: function(data) {
    		    	// console.log("Success!!");
    		    	document.getElementById("training-status").innerHTML = "Training Completed Successfully"
    		    },
    		    error: function(jqXHR, textStatus) {
    		    	//moveOcrProgressBar(90,100,"Not able to read doc due to some technical problems.");
    		    	// console.log("Error!!");
    		    },
    		  });
    	}
    	
    	
    	function uploadFileOfDocSearchChatBot(){
    	
          	 $('#validationArea').html("");
          	 $('#validationArea').hide();
          	 $('#editValidationArea').html("");
          	 $('#editValidationArea').hide();
          	 var moduleName;
          	 var isvalid;
          	 var inputcode = "0";
          	fileUploadResponse = "validating";
          	 if(isEdit){
          		moduleName = getValuesFromInputField("updatedModelName");
          		inputcode = "1"
          		isvalid = fnValidateUpdatedModal();
          	 }else{
          		moduleName = getValuesFromInputField("newModelName");
          		isvalid = fnValidateNewBot();
          	 }
          	
          	 if(isvalid){
          		fnuploadDocToTrainChatbot(inputcode, moduleName);
          	 }
          	 
          	 
          }
			
    	
    	function editModel(modelId){
       		isEdit= true;
       		inputcode = 1;
       		$('#newModelName').val('');
       		$('#newModelDescription').val('');
       		$('#editValidationArea').html('');
  		 	$('#editValidationArea').hide();
       		$('#createModel').hide();
       		$('#knowledgeBotId').hide();
       		$('#dsBotSelectorId').val('');
				configJson = null;
				trainingFileContent = null;
				fileUploadResponse = null;
       		var varConfigTableData = $('#aiDSModalsTable').DataTable().rows().data();
       		for(var i=0; i<varConfigTableData.length; i++)
			{
			 var varTempData = varConfigTableData[i];
			 var varTempId = varTempData['modelId'];
				if(varTempId == modelId)
				{
				    $('#updatedModelName').val(varTempData ['modelName']);
				    $('#updatedModelDescription').val(varTempData ['modelDescription']);
				    $('#editValidationArea').html("");
		  		 	$('#editValidationArea').hide();
   	   		  		$("#uploadUpdatedFile").replaceWith($("#uploadUpdatedFile").val('').clone(true));

				    break;
				}
			}
       		$('#editBot').modal('toggle');
       		$('#updateBot').on('click', function(e){
       			var isValid = fnValidateUpdatedModal();
       			if(modelId!=null && isValid){
       				var updatedBotModelJson = {};
       					updatedBotModelJson['modelId'] = modelId;
       					updatedBotModelJson['modelName'] = getValuesFromInputField("updatedModelName");
       					updatedBotModelJson['modelDescription'] = getValuesFromInputField("updatedModelDescription");
       					updatedBotModelJson['formType'] = "ChatBot";
       					updatedBotModelJson['trainingFile'] = trainingFileContent;
       					updatedBotModelJson['configJson'] = configJson;
       					updatedBotModelJson['serviceName'] = fileName;
       				var strJson = JSON.stringify(updatedBotModelJson);
       				fileUploadResponse = null;
       				configJson = null;
       				trainingFileContent = null;
       				modelId = null;
       				$('#editBot').modal('hide');
       				fnCommonDoAjaxForSave(varcogxtaAIPortalContextPath+"/pages/updateBotModel", strJson,  "fnUpdatedModelSuccess");
       			}
       		});
       	}
       	
       	function fnValidateUpdatedModal(){
       		var isValid = true;
       		var varConfigTableData = $('#aiDSModalsTable').DataTable().rows().data();
       		if(getValuesFromInputField("updatedModelName")==null || getValuesFromInputField("updatedModelName")=='undefined' || getValuesFromInputField("updatedModelName")==''){
       			isValid = false;
       			alert("Please Provide ModelName");
       		}
       		else if(getValuesFromInputField("updatedModelDescription")==null || getValuesFromInputField("updatedModelDescription")=='undefined' || getValuesFromInputField("updatedModelDescription")==''){
       			isValid =false;
       			alert("Please provide Model Description");
       		}
       		else if(fileUploadResponse!=null && fileUploadResponse!='undefined' && fileUploadResponse!=''){
       			if("validating"==fileUploadResponse){
       				isValid = true;
       				fileUploadResponse= null;
       			}
       			else if("Training has done successfully"==fileUploadResponse.message){
       				isValid = true;
       			}else{
       				isValid = false;
           			alert(fileUploadResponse.message);
       			} 
       		}
       		
       		return isValid;
       	}
       	
       	function fnUpdatedModelSuccess(){
       		alert("Updated the model Successfully");
       		$('#editValidationArea').html("");
  		 	$('#editValidationArea').hide();
       		$('#updatedModelName').val('');
       		$('#updatedModelDescription').val('');
       		fnLoadExistingModels();
       	}
       	
       	function deleteModel(inputs){
       		$('#knowledgeBotId').hide();
       		$('#dsBotSelectorId').val('');
       		$('#deleteModal').modal('toggle');
       		$('#deleteConfirm').on('click', function(e){
       			if(null!=inputs){
       				// console.log("inputs  "+inputs);
       				var deleteJson = {};
       				deleteJson['modelId'] = inputs.split(',')[0];
       				deleteJson['trainedBy'] = inputs.split(',')[1];
       				var strJson = JSON.stringify(deleteJson);
       				inputs=null;
       				fnCommonDoAjaxForSave(varcogxtaAIPortalContextPath+"/pages/deleteBotModel", strJson,  "fnDeletedModelSuccess");
       			}
       		});
       	}
       	
       	function fnDeletedModelSuccess(){
       		 alert("Deleted Successfully");
       		fnLoadExistingModels();
       	}
    	
    	function fnuploadDocToTrainChatbot(inputcode,moduleName){
    		var fileInput = document.getElementById('js-upload-files');
         	 
         	var tempFormData = new FormData();
         	var file = fileInput.files[0];
         	tempFormData.append("file", file);
         	tempFormData.append("inputcode", inputcode);
         	tempFormData.append("moduleName", moduleName);
         	// $('#loaderIcon').show();
         	fnCommonToUploadFile(varcogxtaAIPortalContextPath+"/pages/trinDocSeachChatBot",tempFormData,"uploadFileOfDocSearchChatBotSuccess",
         			"uploadFileOfDocSearchChatBotFail");
    	}
    	
    	
    	function uploadFileOfDocSearchChatBotSuccess(data){
    		//console.log("data in uploadFileOfDocSearchChatBotSuccess"+JSON.stringify(data));
    		
    		 $('#loaderIcon').hide();
  	   	  		if(data.message !=null){
  	   		 		var validation_Message = '<strong>'+data.message+'</strong>';
  	   		 		$('#validationArea').html(validation_Message);
  	   		 		$('#validationArea').removeClass('alert-danger');
  	   		 		$('#validationArea').addClass('alert-success');
  	   		  		$('#validationArea').show();
  	   		  		/*$('#editValidationArea').html(validation_Message);
  	       	 		$('#editValidationArea').show();*/
  	   	  		}else{
  	   				$('#validationArea').html("");
  	   		 		$('#validationArea').hide();
  	   		 	 	$('#editValidationArea').html("");
  	       	 		$('#editValidationArea').hide();
  	   	     		$('#js-upload-files').replaceWith($('#js-upload-files').val('').clone(true));
  	   	  		}
  	   	  	$("#js-upload-files").replaceWith($("#js-upload-files").val('').clone(true));
  	   		//$("#uploadUpdatedFile").replaceWith($("#uploadUpdatedFile").val('').clone(true));
  	  		//fnHideLoader();
    	}
    	
    	function uploadFileOfDocSearchChatBotFail(data){
    		// console.log("data  "+JSON.stringify(data));
    			$('#loaderIcon').hide();
	   	  		$('#validationArea').html("");
			  	$('#validationArea').hide();
			 	$('#editValidationArea').html("");
	       	 	$('#editValidationArea').hide();
	       	fnHideLoader();
    	}
		
	function fnChatBot() {
			$('.knowledgeBot').show();	    
	}
	
	function fileupload() {
        var form = document.getElementById("csv_file").files[0];
        var data = new FormData();
        data.append("sampleFile", form);
        // console.log(data);
        
        var xhr = new XMLHttpRequest();       

        xhr.open("POST","./UploadFileServlet", true);

        xhr.send(data);

        xhr.onload = function(e) {

            if (this.status == 200) {
            	
            	var train = {};
            	train["path"]=folderpath;
            	train["method"]=0;
            	train["bot_name"]=Chat_Bot_Name;
            	train["domainx"]="sample";
            	train["source"]="";
            	var strJson = JSON.stringify(train);
				//  console.log("strJson::"+strJson);
				 jQuery.ajax({     
						type:"POST",     
						data: strJson,			
						url: TrainURL,
						dataType: 'json',
						timeout: 995000,
						beforeSend: function(xhr) {
				            xhr.setRequestHeader("Accept", "application/json");
				            xhr.setRequestHeader("Content-Type", "application/json");
				        },	
						success:function(data, textStatus, XMLHttpRequest){			
							document.getElementById("training-status").innerHTML = "Training Completed Successfully"
						},     
						error:function(XMLHttpRequest, textStatus, errorThrown){ 
							document.getElementById("training-status").innerHTML = "Service is currently down"
						}
				 });
            }       
	}
	}

	
function maximizeImage(eve) {

var modal = document.getElementById("myModal");

var img = document.getElementById("myImg");
  //var img = document.getElementsByClassName("myImg");
var modalImg = document.getElementById("img01");
//var captionText = document.getElementById("caption");

  modal.style.display = "block";
  modalImg.src = eve.src;
 
 //captionText.innerHTML = "chatImage";

		    
	}

	 $('#closeMaxImg').click(function() {
		 
		 var modal = document.getElementById("myModal");
			  modal.style.display = "none"; 
		 
		});
    	
         /* function fnuploadDocToTrainDSChatbot(e, inputcode, moduleName){
        	  //fnShowLoader();
        	  $('#loaderIcon').show();
        	  var files = "";
          		
              	 $.ajax({
              	       url: varcogxtaAIPortalContextPath+'/pages/uploadTrainFileToChat',
              	       type: "POST",
              	       data: tempFormData ,
              	       enctype: 'multipart/form-data',
              	       processData: false,
              	       contentType: false
              	     }).done(function(data) {
              	    	  $('#loaderIcon').hide();
              	    	 fileUploadResponse = data;
              	    		//configJson = data.configJson;
              	    		trainingFileContent = data.byteArrayContent;
              	   	  		if(data.message !=null){
              	   		 		var validation_Message = '<strong>'+data.message+'</strong>';
              	   		 		$('#validationArea').html(validation_Message);
              	   		  		$('#validationArea').show();
              	   		  		$('#editValidationArea').html(validation_Message);
              	       	 		$('#editValidationArea').show();
              	   	  		}else{
              	   				$('#validationArea').html("");
              	   		 		$('#validationArea').hide();
              	   		 	 	$('#editValidationArea').html("");
              	       	 		$('#editValidationArea').hide();
              	   	     		$('#uploadFileidButton').replaceWith($('#uploadFileidButton').val('').clone(true));
              	   	  		}
              	   	  	$("#uploadFileidButton").replaceWith($("#uploadFileidButton").val('').clone(true));
              	   		$("#uploadUpdatedFile").replaceWith($("#uploadUpdatedFile").val('').clone(true));
              	  		fnHideLoader();
              	     }).fail(function(jqXHR, textStatus) {
              	    	  	$('#loaderIcon').hide();
              	   	  		$('#validationArea').html("");
              			  	$('#validationArea').hide();
              			 	$('#editValidationArea').html("");
              	       	 	$('#editValidationArea').hide();
              	       	fnHideLoader();
              	     }).progress(function(e){
       	        	console.log("e.lengthComputable "+e.lengthComputable);
       	        }); 
          	}*/
       	
  
    	
   