
var schema_editor = `
<div class="card mt-3 border-0">
<div class="card-header btn-gradient py-2">
<h6 class="m-0 text-center text-light">Step Configurations</h6>
</div>
<div class="card-body text-dark">
<div class="converse">
    <div>
        <div class="row align-items-baseline">
           <div class="col-12 col-lg-2 mb-3">
              <label class="form-label fw-bold-500">Step ID:</label>
              <input disabled id="bot_parameters" value="s0" type="text" class="form-control border-secondary input-sm" autocomplete="off">
           </div>
           <div class="col-12 col-lg-2 mb-3">
              <label class="form-label fw-bold-500">Step Type:</label>
              <select name="parameter_type" id="parameter_type" class="form-control border-secondary">
                <option value="nil"></option>
                <option value="text">text</option>
                <option value="multi_choice">multi_choice</option>
                <option value="single_choice">single_choice</option>
                <option value="number">number</option>
                <option value="date">date</option>
                <option value="path">path</option>
                <option value="ID">ID</option>
                <option value="Yes_or_No">Yes_or_No</option>
                <option value="MM-YYYY">MM-YYYY</option>
                <option value="email_id">email_id</option>
                <option value="mobile_no">mobile_no</option>
            </select>
           </div>
           <div class="col-12 col-lg-6 mb-3">
              <label class="form-label fw-bold-500">Bot Query: <span class="text-danger">(Bot's query or response to user)</span></label>
              <textarea id="bot_query" rows="3" class="form-control border-secondary"></textarea>
           </div>
           <div class="col-12 col-lg-2 mb-3">
              <label class="form-label fw-bold-500">User Response Type:</label>
              <select name="info_type" id="info_type" class="form-control border-secondary">
                  <option value="nil"></option>
                  <option value="free_text">free_text</option>
                  <option value="option_list">option_list</option>
              </select>
           </div>
           <div class="col-12 col-lg-3 mb-3">
              <label class="form-label fw-bold-500">User Response Options: <br /><span class="text-danger">(for option_list, seperate by ";")</span></label>
              <input id="expected_values" type="text" autocomplete="off" placeholder="" class="form-control border-secondary" />
           </div>
           <div class="col-12 col-lg-3 mb-3">
              <label class="form-label fw-bold-500">Check Point Type:</label>
              <select name="check_point" id="check_point" class="form-control border-secondary">
                  <option value="nil"></option>
                  <option value="parameter">Step ID</option>
                  <option value="risk_score">Risk Score</option>
                  <option value="calculation">Calculation</option>
              </select>
           </div>
           <div class="col-12 col-lg-3 mb-3">
              <label class="form-label fw-bold-500">Check Point Input:</label>
              <input id="check_point_input" type="text" autocomplete="off" placeholder="" class="form-control border-secondary">
           </div>
           <div class="col-12 col-lg-3 mb-3">
              <label class="form-label fw-bold-500">Check Point Condition:</label>
              <input id="check_point_response" type="text" autocomplete="off" placeholder="" class="form-control border-secondary">
           </div>
           <div class="col-12 col-lg-4 mb-3">
              <label class="form-label fw-bold-500">Fulfilment Type:</label>
              <select name="ff_endpoint" id="ff_endpoint" class="form-control border-secondary">
                <option value="nil"></option>
                <option value="url">url</option>
                <option value="api">api</option>
                <option value="trigger">trigger</option>
             </select>
           </div>
           <div class="col-12 col-lg-4 mb-3">
              <label class="form-label fw-bold-500">Fulfilment Input:</label>
              <input id="ff_endpoint_input" type="text" autocomplete="off" class="form-control border-secondary" placeholder="" />
           </div>
           <div class="col-12 col-lg-4 mb-3">
              <label class="form-label fw-bold-500">Closure Message:<br><span class="text-danger">(Message to close the conversation)</span></label>
              <textarea id="closure_message"  rows="3" class="form-control border-secondary"></textarea>
           </div>
        </div>


        <div class="row align-items-baseline mt-3">
            <div class="col-12 text-center text-light mb-3 btn-gradient py-2">
               <h6>Advanced Step Configurations</h6>
            </div>
            <div class="col-12 col-lg-2 mb-3">
                <label class="form-label fw-bold-500">Calculations:</label>
                <input id="calculation" type="text" class="form-control border-secondary" autocomplete="off" placeholder="">
            </div>
            <div class="col-12 col-lg-2 mb-3">
                <label class="form-label fw-bold-500">Step Summary:</label>
                <input id="summary_text" type="text" class="form-control border-secondary" autocomplete="off" placeholder="">
            </div>
            <div class="col-12 col-lg-2 mb-3">
                <label class="form-label fw-bold-500">Step Confirmation:</label>
                <input id="confirmation_format" type="text" class="form-control border-secondary" autocomplete="off" placeholder="">
            </div>
           
            <div class="col-12 col-lg-2 mb-3">
                <label class="form-label fw-bold-500">Value for Yes:</label>
                <input id="value_to_yes" type="text" class="form-control border-secondary" autocomplete="off" placeholder="">
            </div>
            <div class="col-12 col-lg-2 mb-3">
                <label class="form-label fw-bold-500">Value for No:</label>
                <input id="value_to_no" type="text" class="form-control border-secondary" autocomplete="off" placeholder="">
            </div>
            <div class="col-12 col-lg-2 mb-3">
                <label class="form-label fw-bold-500">Transfers for Yes:</label>
                <input id="transfer_to_yes" type="text" class="form-control border-secondary" autocomplete="off" placeholder="">
            </div>
            <div class="col-12 col-lg-2 mb-3">
                <label class="form-label fw-bold-500">Transfers for No:</label>
                <input id="transfer_to_no" type="text" class="form-control border-secondary" autocomplete="off" placeholder="">
            </div>
            <div class="col-12 col-lg-2 mb-3" style="display:none;">
                <label class="form-label fw-bold-500">Gender:</label>
                <select name="gender" id="gender" class="form-control border-secondary">
                    <option value="both">both</option>
                    <option value="male">male</option>
                    <option value="female">female</option>
                </select>
            </div>
        </div>
    </div>
</div>
</div>
</div>`;


$(document).on('change', '#schema_upload', function(event) {
    var uploadedFile = event.target.files[0]; 
    
     if(uploadedFile.type !== "application/json") { 
        alert("Wrong file type == " + uploadedFile.type); 
        return false;
    }

    if (uploadedFile) {
        var readFile = new FileReader();
        readFile.onload = function(e) { 
            var contents = e.target.result;
            var json = JSON.parse(contents);
            $('#schema_div').html('');
            for(t in json) {
                if(typeof json[t] === 'object'){
                    $('#schema_div').append(schema_editor);
                    // console.log(json[t])
                    var htmtemp = '#schema_div .card'
                    $(htmtemp).eq(t).find('#bot_parameters').val(json[t].bot_parameters)
                    $(htmtemp).eq(t).find('#expected_values').val(json[t].expected_values)
                    $(htmtemp).eq(t).find('#check_point_input').val(json[t].check_point_input)
                    $(htmtemp).eq(t).find('#check_point_response').val(json[t].check_point_response)
                    $(htmtemp).eq(t).find('#ff_endpoint_input').val(json[t].ff_endpoint_input)
                    $(htmtemp).eq(t).find('#calculation').val(json[t].calculation)
                    $(htmtemp).eq(t).find('#summary_text').val(json[t].summary_text)
                    $(htmtemp).eq(t).find('#confirmation_format').val(json[t].confirmation_format)
                    $(htmtemp).eq(t).find('#value_to_yes').val(json[t].value_to_yes)
                    $(htmtemp).eq(t).find('#value_to_no').val(json[t].value_to_no)
                    $(htmtemp).eq(t).find('#transfer_to_yes').val(json[t].transfer_to_yes)
                    $(htmtemp).eq(t).find('#transfer_to_no').val(json[t].transfer_to_no)
                    $(htmtemp).eq(t).find('#bot_query').val(json[t].bot_query)
                    $(htmtemp).eq(t).find('#closure_message').val(json[t].closure_message)
                    $(htmtemp).eq(t).find('#parameter_type').val(json[t].parameter_type)
                    $(htmtemp).eq(t).find('#info_type').val(json[t].info_type)
                    $(htmtemp).eq(t).find('#check_point').val(json[t].check_point)
                    $(htmtemp).eq(t).find('#ff_endpoint').val(json[t].ff_endpoint)
                }
            }
            $('#schema_name').val(json['schema_name']);
            $('#invoke_intents').val(json['invoke_intents']);
            $('#intent_type').val(json['intent_type']);
        };
        readFile.readAsText(uploadedFile);
    } else { 
        console.log("Failed to load file");
    }
});