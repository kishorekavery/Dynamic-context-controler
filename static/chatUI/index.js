(function ($) {

    "use strict";

    var fullHeight = function () {

        $('.js-fullheight').css('height', $(window).height());
        $(window).resize(function () {
            $('.js-fullheight').css('height', $(window).height());
        });

    };
    fullHeight();

    $('#sidebarCollapse').on('click', function () {
        $('#sidebar, #content').toggleClass('active');
    });

    var requiredCheckboxes = $('.setsgroup :checkbox[required]');
    requiredCheckboxes.change(function(){
        if(requiredCheckboxes.is(':checked')) {
            requiredCheckboxes.removeAttr('required');
        } else {
            requiredCheckboxes.attr('required', 'required');
        }
    });

    fnChatBot();
    // initiate_step();

})(jQuery);

$(document).ready(function(){
    checkCookie();
    // botlist();
    $('.chatbot_name span').text(Chat_Bot_Name);
    $('.chatbot_input_name').val(Chat_Bot_Name);
})

var cname="CogxtaTuteUser";

function signin_call(e) {
    e.preventDefault();
    var signin_mail = document.getElementById("signin_mail").value;
    var signin_pwd = document.getElementById("signin_password").value;

    var clickInput = JSON.stringify({
        "signin_mail": signin_mail,
        "signin_pwd": signin_pwd
    });
    $('#signin_btn').prop('disabled', true).find('.login-spinner').removeClass('d-none')
    // msgDiv.innerHTML = "<img src='static/images/loader.gif'></img>";
    // msgDiv.style.display='block';

    $.ajax({
        url: signinURL,
        type: "POST",
        data: clickInput,
        dataType: 'json',
        timeout: 195000,
        beforeSend: function (xhr) {
            xhr.setRequestHeader("Accept", "application/json");
            xhr.setRequestHeader("Content-Type", "application/json");
        },
        success: function (data) {
            $('#signin_btn').prop('disabled', false).find('.login-spinner').addClass('d-none')
            // msgDiv.style.display='none';
            // alert(data['message']);
            if (data['status'] == 200) {
                window.location.reload();
                $('#ustatus').show().find('.ustatus').text(signin_mail);
                $('.nav-link.register, .signinlink').hide();
                // document.getElementById('ustatus').innerHTML = signin_mail;
                document.getElementById("signin_mail").value = "";
                document.getElementById("signin_password").value = "";
                setCookie(cname, signin_mail, 90);
                // document.getElementById('signinDiv').style.display = 'none';
                // document.getElementById("signoutDiv").style.display = "block";
            } else {
                alert(data.message)
            }

        },
        error: function (jqXHR, textStatus) {
            $('#signin_btn').prop('disabled', false).find('.login-spinner').addClass('d-none')
            // msgDiv.style.display='none';
            alert("Unable to signin. Please mail to connect@cogxta.com");
        },
    });
}

function setCookie(cname, cvalue, exdays) {
    $('#ustatus .ustatus').text(cvalue);
    // if (cvalue != "") {
    //     // document.getElementById("signoutDiv").style.display = "block";
    // }
    // else {
    //     // document.getElementById("signoutDiv").style.display = "none";
    // }

    const d = new Date();
    d.setTime(d.getTime() + (exdays * 24 * 60 * 60 * 1000));
    let expires = "expires=" + d.toUTCString();
    document.cookie = cname + "=" + cvalue + ";" + expires;
}


function getCookie(cname) {
    let ca = document.cookie.split(';');
    //alert(ca);
    for (let i = 0; i < ca.length; i++) {
        let c = ca[i].split("=");
        if (c[0].trim() == cname) {
            return decodeURIComponent(c[1]);
        }
    }
    return "";
}

function getUserName(){
    var cvalue = getCookie(cname);
    if (cvalue != "" || cvalue.length > 0) {
        cvalue = cvalue.split('');
        cvalue = cvalue[0].toUpperCase();
    } else {
        cvalue = 'G';
    }
    return cvalue;
}


function checkCookie() {
    // Get cookie using our custom function
    var cvalue = getCookie(cname);
    // console.log(cvalue)
    if (cvalue != "" || cvalue.length > 0) {
        $('#ustatus').show().find('.ustatus').text(cvalue);
        $('.signinlink').hide();
        // document.getElementById("ustatus").innerHTML = cvalue;
        // document.getElementById("signoutDiv").style.display = "block";
        //alert("logged-in");
    }
    else {
        
        $('#ustatus').hide().find('.ustatus').text('');
        $('.signinlink').show();
        $('#loginModal').modal('show');
        //alert(window.location.href.split("/")[3].replace("#",''));
        // if (window.location.href.split("/")[3].replace("#", '') != "register") {
        //     document.getElementById("signinDiv").style.display = 'block';
        // }
        // document.getElementById("ustatus").innerHTML = "Sign In";
        // document.getElementById("signoutDiv").style.display = "none";
        setCookie(cname, "", 0);
    }
}

function signout() {
    $('#ustatus').hide().find('.ustatus').text('');
    $('.signinlink').show();
    setCookie(cname, "", 0);
    // alert("SignOut successful.");
    window.location.reload();
    // if (document.getElementById("ustatus").innerHTML != "Sign In") {
    //     document.getElementById("ustatus").innerHTML = "Sign In";
        
    //     // document.getElementById("signoutDiv").style.display = "none";
    //     alert("SignOut successful.");
    //     // document.getElementById("signinDiv").style.display = 'none';
    // }
    // else {
    //     alert("You are not Signed In !!!")
    // }
}

$('.chat_submit_box textarea').on('keydown', function (e) {
    if (e.which == 13) { e.preventDefault(); }
}).on('focus input', function () {
    $(this).height(1);
    var totalHeight = $(this).prop('scrollHeight') - parseInt($(this).css('padding-top')) - parseInt($(this).css('padding-bottom'));
    $(this).height(totalHeight);
}).on('blur', function(){
    $(this).css('height', 'auto');
});

$(document).on('click', '.card-bot .card-botbg', function(e){
    if($(e.target).hasClass('fa-cog') == false){
        $(this).parent().addClass('active').parent().siblings().find('.card-bot').removeClass('active')
        $('#chatListId').html('');
        Chat_Bot_Name = $('.card-bot.active .card-title').text();
        $('.chatbot_name span').text(Chat_Bot_Name);
        $('.chatbot_input_name').val(Chat_Bot_Name);
        var userid = getCookie(cname);
        User_id = userid==''?User_id:userid;
    } else {
        Chat_Bot_Name = $(this).find('.card-title').text();
        $('#settingModal .chatbot_name span').text(Chat_Bot_Name);
        $('#settingModal .chatbot_input_name').val(Chat_Bot_Name);
    }
})

$(document).on('click','#sidebar ul li',function(){
    if($.trim($(this).text()) == 'Configurations'){
        if(getCookie(cname)==''){
            $('#loginModal').modal('show');
        } else {
            $('#sidebar').removeClass('active');
            $(this).addClass('active').siblings().removeClass('active');
            $('.section-list section').eq($(this).index()).removeClass('d-none').siblings().addClass('d-none');
        }
    } else {
        $('#sidebar').removeClass('active');
        $(this).addClass('active').siblings().removeClass('active');
        $('.section-list section').eq($(this).index()).removeClass('d-none').siblings().addClass('d-none');
    }
})

$(window).on('load resize', function () {
    $('.chat_box').height($(window).height() - 180)
})
$(document).on('click','.right-section .navbar-toggle',function(){
    $('.left-section').toggleClass('active')
})

function register(){
    $('#loginModal').modal('hide');
    $('#registerModal').modal('show');
}

function registerClose(){
    $('#registerModal').modal('hide');
}

function login(){
    $('#loginModal').modal('show');
    $('#registerModal').modal('hide');
}

function loginClose(e){
  $('#loginModal').modal('hide');
}

function initiate_step() {
    document.getElementById('schema_div').innerHTML = schema_editor;
}

function get_schema_data() {
    var templates = document.getElementsByClassName("converse");
    var step_data = {};
    step_data['schema_name'] = document.getElementById('schema_name').value;
    step_data['invoke_intents'] = document.getElementById('invoke_intents').value;
    step_data['intent_type'] = document.getElementById('intent_type').value;

    for (var t = 0; t < templates.length; t++) {
        var temp = templates.item(t);
        //alert(temp.outerHTML);
        sid = t.toString();
        step_data[sid] = {};

        var input_tags = temp.getElementsByTagName('input');
        for (g = 0; g < input_tags.length; ++g) {
            e = input_tags[g];
            step_data[sid][e.id] = e.value;
        }

        var text_tags = temp.getElementsByTagName('textarea');
        for (g = 0; g < text_tags.length; ++g) {
            e = text_tags[g];
            step_data[sid][e.id] = e.value;
        }

        var select_tags = temp.getElementsByTagName('select');
        for (g = 0; g < select_tags.length; ++g) {
            e = select_tags[g];
            step_data[sid][e.id] = e.value;
        }

    };

    //alert(JSON.stringify(step_data));
    return step_data;
}

function add_step() {
    step_data = get_schema_data();
    sc_div = document.getElementById("schema_div");
    schema_data = sc_div.innerHTML;
    schema_data = schema_data + schema_editor;
    sc_div.innerHTML = schema_data;

    var templates = document.getElementsByClassName("converse");
    document.getElementById('schema_name').value = step_data['schema_name'];
    document.getElementById('invoke_intents').value = step_data['invoke_intents'];
    document.getElementById('intent_type').value = step_data['intent_type'];

    // element wise iteration, start from 0. else, the elements get skipped
    for (var t = 0; t < templates.length; t++) {
        var temp = templates.item(t);
        //alert(temp.outerHTML);
        sid = t.toString();

        var input_tags = temp.getElementsByTagName('input');
        for (g = 0; g < input_tags.length; ++g) {
            e = input_tags[g];
            if (e.id == "bot_parameters") {
                e.disabled = false;
                e.value = "s" + sid;
                e.disabled = true;
            }
            else {
                e.value = step_data[sid][e.id];
            }

        }

        var text_tags = temp.getElementsByTagName('textarea');
        for (g = 0; g < text_tags.length; ++g) {
            e = text_tags[g];
            e.value = step_data[sid][e.id];
        }

        var select_tags = temp.getElementsByTagName('select');
        for (g = 0; g < select_tags.length; ++g) {
            e = select_tags[g];
            e.value = step_data[sid][e.id];
        }

    };

}

function remove_step(){
    $('#schema_div .card').last().remove();
}

function save_schema() {
    step_data = JSON.stringify(get_schema_data());
    schema_name = document.getElementById('schema_name').value;

    // if (schema_name == ""){
    //     alert("Schema name is empty !!!");
    //     return;
    // }
    // //alert(JSON.stringify(step_data['0']));
    // var csv_header = "invoke_intents,<>,intent_type,<>,bot_parameters,<>,parameter_type,<>,bot_query,<>,info_type,<>,expected_values,<>,check_point,<>,check_point_input,<>,check_point_response,<>,ff_endpoint,<>,ff_endpoint_input,<>,closure_message,<>,calculation,<>,summary_text,<>,confirmation_format,<>,value_to_yes,<>,value_to_no,<>,transfer_to_yes,<>,transfer_to_no,<>,gender,||";

    // var csv_values="";

    // for (let [s_key, s_value] of Object.entries(step_data)){

    //     step_value="";
    //     step_value = step_value + step_data["invoke_intents"] + ",<>,";
    //     step_value = step_value + step_data["intent_type"] + ",<>,";

    //     if (!["schema_name", "invoke_intents", "intent_type"].includes(s_key)){

    //         //alert(JSON.stringify(s_value));
    //         step_value = step_value + s_value["bot_parameters"] + ",<>,";
    //         step_value = step_value + s_value["parameter_type"] + ",<>,";
    //         step_value = step_value + s_value["bot_query"].replace(",",";") + ",<>,";
    //         step_value = step_value + s_value["info_type"] + ",<>,";
    //         step_value = step_value + s_value["expected_values"].replace(",",";") + ",<>,";
    //         step_value = step_value + s_value["check_point"] + ",<>,";
    //         step_value = step_value + s_value["check_point_input"].replace(",",";") + ",<>,";
    //         step_value = step_value + s_value["check_point_response"].replace(",",";") + ",<>,";
    //         step_value = step_value + s_value["ff_endpoint"] + ",<>,";
    //         step_value = step_value + s_value["ff_endpoint_input"] + ",<>,";
    //         step_value = step_value + s_value["closure_message"].replace(",",";") + ",<>,";
    //         step_value = step_value + s_value["calculation"] + ",<>,";
    //         step_value = step_value + s_value["summary_text"].replace(",",";") + ",<>,";
    //         step_value = step_value + s_value["confirmation_format"].replace(",",";") + ",<>,";
    //         step_value = step_value + s_value["value_to_yes"].replace(",",";") + ",<>,";
    //         step_value = step_value + s_value["value_to_no"].replace(",",";") + ",<>,";
    //         step_value = step_value + s_value["transfer_to_yes"] + ",<>,";
    //         step_value = step_value + s_value["transfer_to_no"] + ",<>,";
    //         step_value = step_value + "both" + ",||";

    //         step_value = step_value.replace("\n","");
    //         csv_values=csv_values+step_value+"\n"
    //     }


    // }

    // //alert(csv_values);return;
    // csv_data = csv_header + "\n" + csv_values

    // Creating a Blob for having a csv file format 
    // and passing the data with type
    const blob = new Blob([step_data], { type: 'text/json' });

    // Creating an object for downloading url
    const url = window.URL.createObjectURL(blob)

    // Creating an anchor(a) tag of HTML
    const a = document.createElement('a')

    // Passing the blob downloading url 
    a.setAttribute('href', url)

    // Setting the anchor tag attribute for downloading
    // and passing the download file name
    a.setAttribute('download', schema_name + '.json');

    // Performing a download with click
    a.click()

}



function uploadImage() {
    document.getElementById("upload-status").innerHTML = "Uploading...";
    var form = document.getElementById("imageToUpload").files[0];
    var data = new FormData();
    data.append("filename", form);

    var xhr = new XMLHttpRequest();
    xhr.open("POST", uploadURL, true);
    xhr.send(data);
    xhr.onload = function (e) {
        if (this.status == 200) {
            document.getElementById("upload-status").innerHTML = this.responseText;
            alert(this.responseText);
        }
        else {
            document.getElementById("upload-status").innerHTML = "Unable to upload. Mail to connect@cogxta.com";
            alert(this.responseText);
        }
    }
}


function fileOps_api(editInput) {
    //alert(editInput);
    file_div.innerHTML = '';
    msgDiv = document.getElementById("msgDiv");
    content_type = editInput["content_type"]; //alert(content_type, "in fileOps_api")

    msgDiv.innerHTML = "<img src='static/images/loader.gif'></img>";
    msgDiv.style.display = "block";

    $.ajax({
        url: editURL,
        type: "POST",
        data: JSON.stringify(editInput),
        dataType: 'json',
        timeout: 195000,
        beforeSend: function (xhr) {
            xhr.setRequestHeader("Accept", "application/json");
            xhr.setRequestHeader("Content-Type", "application/json");
        },
        success: function (data) {
            msgDiv.style.display = "none";
            //alert(JSON.stringify(data));

            if (data["status"] == 500) {
                alert(data["msg"]);
            }

        },
        error: function (jqXHR, textStatus) {
            msgDiv.style.display = "none";
            alert("Lab operations failed");
        },
    });
}

function chatlist(){
    $.ajax({
        url: apiURL+'/ai/bots',
        type: "GET",
        dataType: 'json',
        timeout: 195000,
        beforeSend: function (xhr) {
            // xhr.setRequestHeader("Accept", "application/json");
            // xhr.setRequestHeader("Content-Type", "application/json");
        },
        success: function (data) {
            // msgDiv.style.display = "none";
            alert(JSON.stringify(data));

            // if (data["status"] == 500) {
            //     alert(data["msg"]);
            // }

        },
        error: function (jqXHR, textStatus) {
            // msgDiv.style.display = "none";
            // alert("Lab operations failed");
        },
    });
}

$(document).ready(function () {
    $("#signup_btn").click(function (e) {
        e.preventDefault();
        $('#signup_btn').prop('disabled', true).find('.spinner-border').removeClass('d-none');
        signup_call();
        })
});


function clickEvent(first, last) {
    if (first.value.length) {
        document.getElementById(last).focus();
    }
}


function sendOTP(otpstring) {
    $.ajax({
        type: "POST",
        url: send_otp_url,
        data: otpstring,
        dataType: "json",
        contentType: "application/json",
        success: function () {
            // var modalInstance = new bootstrap.Modal(document.getElementById('otpModal'));
            // var modal = document.getElementById('otpModal');
            // modalInstance.show(modal);
            $('#registerModal').modal('hide');
            $('#otpModal').modal('show');

            // document.getElementById("myForm").style.display = "block";
        },
        error: function () {
            alert("Server Issue");
        }
    });
}

function reg_with_otp(verified) {
    var reg_name = document.getElementById("signup_name").value;
    var reg_mobile = document.getElementById("signup_mobile").value;
    var reg_mail = document.getElementById("signup_mail").value;
    var reg_org = document.getElementById("signup_org").value;
    // var i1 = '0';
    // var i2 = '0';
    // var i3 = '0';
    // var req = document.getElementById("req").value + " From: " + reg_org;

    // if (document.getElementById('i1').checked) {
    //     var i1 = '1';
    // }

    // if (document.getElementById('i2').checked) {
    //     var i2 = '1';
    // }

    // if (document.getElementById('i3').checked) {
    //     var i3 = '1';
    // }



    if (verified != 0) {

        var clickInput = JSON.stringify({
            "reg_name": reg_name,
            "reg_mobile": reg_mobile,
            "reg_mail": reg_mail,
            "otp_status": verified
        });

        // msgDiv.innerHTML = "<img src='static/images/loader.gif'></img>";
        // msgDiv.style.display = 'block';
        $('#signup_btn').prop('disabled', true).find('.spinner-border').removeClass('d-none');

        $.ajax({
            url: signupURL,
            type: "POST",
            data: clickInput,
            dataType: 'json',
            timeout: 195000,
            beforeSend: function (xhr) {
                xhr.setRequestHeader("Accept", "application/json");
                xhr.setRequestHeader("Content-Type", "application/json");
            },
            success: function (data) {
                $('#signup_btn').prop('disabled', false).find('.spinner-border').addClass('d-none');
                // msgDiv.style.display = 'none';
                //alert(JSON.stringify(data))
                //alert(data['message']);
                window.location.href = "/";
            },
            error: function (jqXHR, textStatus) {
                $('#signup_btn').prop('disabled', false).find('.spinner-border').addClass('d-none');
                // msgDiv.style.display = 'none';
                alert("Unable to register. Please mail to connect@cogxta.com");
            },
        });
    }
    else {
        alert("Unable to verify OTP !");
    }
}


function signup_call() {
    var signup_name = document.getElementById("signup_name").value;
    var signup_mobile = document.getElementById("signup_mobile").value;
    var signup_mail = document.getElementById("signup_mail").value;
    var signup_org = document.getElementById("signup_org").value;
    var signup_pwd = document.getElementById("signup_password").value;
    var signup_repwd = document.getElementById("signup_repassword").value;
    //var auth_code = document.getElementById("signup_code").value;
    //var verifyDiv = document.getElementById("verifyDiv");
    // var signupDiv = document.getElementById("signupDiv");
    var auth_code = ""

    //alert(topics);

    var clickInput = JSON.stringify({
        "signup_name": signup_name,
        "signup_mobile": signup_mobile,
        "signup_mail": signup_mail,
        "signup_org": signup_org,
        "signup_pwd": signup_pwd,
        "signup_repwd": signup_repwd,
        "auth_code": auth_code
    });

    //alert(clickInput);

    // msgDiv.innerHTML = "<img src='static/images/loader.gif'></img>";
    // msgDiv.style.display = 'block';
    
    $('#signup_btn').prop('disabled', true).find('.spinner-border').removeClass('d-none');

    $.ajax({
        url: signupURL,
        type: "POST",
        data: clickInput,
        dataType: 'json',
        timeout: 195000,
        beforeSend: function (xhr) {
            xhr.setRequestHeader("Accept", "application/json");
            xhr.setRequestHeader("Content-Type", "application/json");
        },
        success: function (data) {

            // msgDiv.style.display = 'none';
            $('#signup_btn').prop('disabled', false).find('.spinner-border').addClass('d-none');

            if (data['status'] == 200) {
                alert("SignUp Successful");
                document.getElementById("signup_name").value = "";
                document.getElementById("signup_mobile").value = "";
                document.getElementById("signup_mail").value = "";
                document.getElementById("signup_password").value = "";
                document.getElementById("signup_repassword").value = "";
                //document.getElementById("signup_code").value = "";
                setCookie(cname, signup_mail, 90);
                location.reload();
                //verifyDiv.style.display='none';

            }
            else {
                alert(data['message']);
            }

        },
        error: function (xhr, status, error) {
            // msgDiv.style.display = 'none';
            $('#signup_btn').prop('disabled', false).find('.spinner-border').addClass('d-none');
            alert("Unable to complete signup. Please mail to connect@cogxta.com");
        },
    });

}

// Create new bot
function registerBot(e){
    var User_id=document.getElementById("user_mail").innerHTML;
    if(User_id == ""){
        alert("Please login to add new bots.");
        return false;
    }
    var form_data = new FormData($('#createbot')[0]);
    form_data.append('userid', User_id)
    // console.log(form_data)
    $.ajax({
        type: 'POST',
        url: uploadURL,
        data: form_data,
        processData: false,
        contentType: false,
        beforeSend: function(){
            $('#regbot_btn').prop('disabled', true).find('.spinner-border').removeClass('d-none');
        },
        success: function(data) {
            alert(data['message']);
            $('#regbot_btn').prop('disabled', false).find('.spinner-border').addClass('d-none');
            $('#botModal').modal('hide');
            document.getElementById("createbot").reset();
            botlist();
            // handle response here...
        }
    });
    return false;
}

// Bot settings
function settingBot(e){
    var User_id=document.getElementById("user_mail").innerHTML;
    if(User_id == ""){
        alert("Please login to train bots.");
        return false;
    }
    var form_data = new FormData($('#chatsettings')[0]);
    form_data.append('userid', User_id)
    // console.log(form_data)
    $.ajax({
        type: 'POST',
        url: uploadURL,
        data: form_data,
        processData: false,
        contentType: false,
        beforeSend: function(){
            $('#setting_btn').prop('disabled', true).find('.spinner-border').removeClass('d-none');
        },
        success: function(data) {
            alert(data['message']);
            $('#setting_btn').prop('disabled', false).find('.spinner-border').addClass('d-none');
            $('#settingModal').modal('hide');
            document.getElementById("chatsettings").reset();
        }
    });
    return false;
}

// Bot List
function botlist(){
    var User_id=document.getElementById("user_mail").innerHTML;
    // alert(User_id);
    // if(User_id == ""){
    //     alert("Please login to load bots.");
    //     return false;
    // }
    
    var htm = "";
    $.ajax({
        url: botURL,
        type: "POST",
        data: JSON.stringify({'userid': User_id}),
        dataType: 'json',
        timeout: 195000,
        beforeSend: function (xhr) {
            xhr.setRequestHeader("Accept", "application/json");
            xhr.setRequestHeader("Content-Type", "application/json");
            $('.botlist .listbot').html('<div class="d-flex justify-content-center mt-5"><div class="spinner-border" role="status"><span class="visually-hidden">Loading...</span></div></div>');
            
        },
        success: function (data) {
            // alert(data.length);
            if(data.length >0){
                for(i=0;i<data.length;i++){
                    if(i == 0){
                        htm = htm + '<div class="col-12 col-lg-4 mb-4"><div class="card card-bot active">'
                    } else {
                        htm = htm + '<div class="col-12 col-lg-4 mb-4"><div class="card card-bot">'
                    }
                    htm = htm +  '<div class="card-body p-3 position-relative card-botbg">'
                    htm = htm +  '<h5 class="card-title fs-5 pe-5 m-0">'+data[i][0]+'</h5>'
                    // htm = htm +  '<p class="card-text"></p>'
                    htm = htm +  '<div class="position-absolute top-0 end-0 p-3 me-4 icon"><span class="bi bi-check-circle-fill fs-5"></span></div>'  
                    htm = htm +  '<button class="position-absolute chat-settings1" data-bs-toggle="modal" data-bs-target="#settingModal">'
                    htm = htm + '<i class="fa fa-cog fs-5 text-light"></i></button></div><div class="card-body">'+data[i][1]+'</div><div class="card-footer text-center">'
                    if(data[i] != 'test'){
                        htm = htm + '<a href="javascript:;" style="color:red;">Delete</a>'
                    } else {
                        htm = htm + '<p class="py-1"></p>'
                    }
                    htm= htm + '</div></div></div>'
                }
            }
            $('.botlist .listbot').html(htm);
            setTimeout(function(){
                Chat_Bot_Name = $('.card-bot.active .card-title').text();
                $('.chatbot_name span').text(Chat_Bot_Name);
                $('.chatbot_input_name').val(Chat_Bot_Name);
                var userid = getCookie(cname);
                User_id = userid==''?User_id:userid;
            }, 1000)
            
            // $('#signin_btn').prop('disabled', false).find('.login-spinner').addClass('d-none')
            // msgDiv.style.display='none';
            // alert(data['message']);
            // console.log(data)
            // if (data['status'] == 200) {
            // } else {
            //     alert(data.message)
            // }

        },
        error: function (jqXHR, textStatus) {
            // $('#signin_btn').prop('disabled', false).find('.login-spinner').addClass('d-none')
            // msgDiv.style.display='none';
            // alert("Unable to signin. Please mail to connect@cogxta.com");
        },
    });
}

$(document).on('click', '.card-bot a', function(){
    var User_id=document.getElementById("user_mail").innerHTML;
    var title = $(this).parents('.card-bot').find('.card-title').text();
    $.ajax({
        url: deleteURL,
        type: "POST",
        data: JSON.stringify({'botname': title, 'userid':User_id}),
        dataType: 'json',
        timeout: 195000,
        beforeSend: function (xhr) {
            xhr.setRequestHeader("Accept", "application/json");
            xhr.setRequestHeader("Content-Type", "application/json");
            
        },
        success: function (data) {
            alert(JSON.stringify(data));
            botlist();
           
        },
        error: function (jqXHR, textStatus, error) {
            // $('#signin_btn').prop('disabled', false).find('.login-spinner').addClass('d-none')
            // msgDiv.style.display='none';
            alert(error.message);
        },
    });
})

$(document).on('click', '.chat_message_time .fa-rating', function(){
    var flag = 0;
    $(this).siblings().removeClass('text-success text-danger');
    if($(this).hasClass('fa-thumbs-up')){
        flag = 1;
        $(this).addClass('text-success')
    } else {
        $(this).addClass('text-danger')
    }
   
    $.ajax({
        url: "/api/resratings",
        type: "POST",
        data: JSON.stringify({'flag': flag}),
        dataType: 'json',
        timeout: 195000,
        beforeSend: function (xhr) {
            xhr.setRequestHeader("Accept", "application/json");
            xhr.setRequestHeader("Content-Type", "application/json");
            
        },
        success: function (data) {
           
        },
        error: function (jqXHR, textStatus, error) {
        },
    });
})

// Add comments

$(document).on('click', '.addcomment', function(){
    $('#commentModal').modal('show');
    $('#commentModal #imgid').val($(this).data('imgid'));
})


$(document).on('click', '.close', function(){
    debugger
    $('#commentModal').modal('hide');
    // $('#commentModal #imgid').val($(this).data('imgid'));
});

function close(e){
    $('#commentModal').modal('hide'); 
}
function addComment(e){
    e.preventDefault();
    if($('#comments').val() == ''){
        alert('Please enter your comment');
        return false;
    }
    $.ajax({
        url: "/api/addcomment",
        type: "POST",
        data: JSON.stringify({'comments': $('#comments').val(), 'imgid': $('#imgid').val()}),
        dataType: 'json',
        timeout: 195000,
        beforeSend: function (xhr) {
            xhr.setRequestHeader("Accept", "application/json");
            xhr.setRequestHeader("Content-Type", "application/json");
            $('#commbtn').prop('disabled', true).find('.spinner-border').removeClass('d-none');
        },
        success: function (data) {
            $('#commbtn').prop('disabled', false).find('.spinner-border').addClass('d-none');
            alert('Your comments saved successfully')
            $('#commentModal').modal('hide');
            $('#comments').val('')
        },
        error: function (jqXHR, textStatus, error) {
        },
    });
}


$(document).on('keyup','#sendMsgId', function (e) {
	var keycode = e.keyCode || e.which;
    checkCookie()
	//alert("keycode  "+keycode);
	if (keycode === 13) {
		fnChatbotMsgResp();
	}
});