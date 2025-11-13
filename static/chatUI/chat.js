/**
 * 
 */

//DO NOT REMOVE : GLOBAL FUNCTIONS!
var authName = "";
var urlDtls = "";

$(document).ready(function() {

 $(document).on('click', "#botRemoveClass", function () {
	$('#knowledgeBotId').hide();
 });


 $(document).on('click',"#searchRemoveClass",function () {
	$('#sidebar_secondary_Search_result').hide();
 });


// $( "div.knowledgeBot" ).resizable({
// handles:"all",
// minHeight: 350,
// minWidth: 324,
// // alsoResize: "#mainBody"
// });


// $( "div.knowledgeBot" ).draggable({cursor:"move",cancel: '.wordBreak,#sendMsgId',containment: 'document',
//  create: function( event, ui ) {
// 		$(this).css({
// 			//top: $(this).position().top,
// 			bottom: "0"
// 		});
// 	},
// 	start: function( event, ui ) {
// 		$(this).css({
// 		   // top: $(this).position().top,
// 			bottom: "auto"
// 		});
// 	},
// 	stop: function( event, ui ) {
// 		$(this).css({
// 		   // top: $(this).position().top,
// 			bottom: "auto"
// 		});
// 	}});


/*  $( "div#sidebar_secondary_Search_result" ).draggable({cursor:"move",containment:"parent"}); */
// $( "div#sidebar_secondary_Search_result" ).draggable({cursor:"move",cancel: '.wordBreak,#searchBotDescriptionId',containment: 'document',
//  create: function( event, ui ) {
// 		$(this).css({
// 			//top: $(this).position().top,
// 			bottom: "54px"
// 		});
// 	},
// 	start: function( event, ui ) {
// 		$(this).css({
// 			//top: $(this).position().top,
// 			bottom: "auto"
// 		});
// 	},
// 	stop: function( event, ui ) {
// 		$(this).css({
// 			//top: $(this).position().top,
// 			bottom: "auto"
// 		});
// 	}});

});



//search - Inactive served from search.js
/*var search_box = document.getElementById("squery");
search_box.addEventListener("keyup", function(event) {
    if (event.keyCode === 13) {
        // Cancel the default action, if needed
        event.preventDefault();
        // Trigger the button element with a click
        document.getElementById("sBtn").click();
    }
});
*/


// transfer the search query to tute window - Inactive (document links displayed here)
/*
function transfersearch() {
  window.open('mltute.html?squery='+document.getElementById("squery").value);
}
*/
