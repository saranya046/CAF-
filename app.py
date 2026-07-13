import streamlit as st
import os
import json
import time
import uuid
from datetime import datetime

# Import CAF configuration & DB initializer
import config
import database

# Initialize local JSON database collections on startup
database.init_db()

# Import CAF business modules
import modules.storage as storage
from modules.models import Context, Version, Variant, Feedback, Iteration
import modules.question_engine as q_engine
import modules.context_builder as c_builder
import modules.instruction_builder as i_builder
import modules.version_control as v_control
import modules.variant_generator as var_gen
import modules.feedback as fb_module
import modules.iteration as it_module
import modules.utils as utils

# --- Page configuration ---
st.set_page_config(
    page_title="Restaurant Context Assembly Framework (CAF)",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Premium Global Styles ---
st.markdown(
    """
    <style>
    .metric-card {
        background-color: #f8f9fa;
        border: 1px solid #e9ecef;
        border-radius: 8px;
        padding: 15px;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .metric-value {
        font-size: 24px;
        font-weight: bold;
        color: #1E3A8A;
    }
    .metric-label {
        font-size: 14px;
        color: #6B7280;
        margin-top: 5px;
    }
    .sidebar-title {
        font-size: 20px;
        font-weight: bold;
        color: #1E3A8A;
        margin-bottom: 20px;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# --- Sidebar Controls ---
st.sidebar.markdown("<div class='sidebar-title'>🍽️ Restaurant CAF</div>", unsafe_allow_html=True)

# Navigation Menu
nav_selection = st.sidebar.radio(
    "Navigation Menu",
    [
        "Home",
        "Question Engine",
        "Context Builder",
        "Instruction Builder",
        "Version Control",
        "Variant Generator",
        "Feedback",
        "Iteration History",
        "Dashboard"
    ]
)

# Reset timer if navigation changes
if "current_page" not in st.session_state or st.session_state["current_page"] != nav_selection:
    st.session_state["current_page"] = nav_selection
    if nav_selection == "Feedback":
        st.session_state["feedback_start_time"] = time.time()

# Project Selection Dropdown
all_contexts = storage.get_contexts()
active_project_id = st.session_state.get("active_project_id")

# If the session active project is deleted or not found, clear it
if active_project_id and not any(c.context_id == active_project_id for c in all_contexts):
    active_project_id = None
    st.session_state["active_project_id"] = None

# Show selectbox if there are projects
if all_contexts:
    # Sort projects: latest updated first
    all_contexts.sort(key=lambda x: x.updated_at, reverse=True)
    
    # We create labels matching "Restaurant Name (ID)"
    project_options = []
    project_mapping = {}
    default_index = 0
    
    for idx, c in enumerate(all_contexts):
        name = c.data.get("restaurant_name", "Unnamed")
        label = f"{name} ({c.context_id})"
        project_options.append(label)
        project_mapping[label] = c.context_id
        if active_project_id == c.context_id:
            default_index = idx
            
    st.sidebar.divider()
    selected_label = st.sidebar.selectbox(
        "Active Restaurant Project",
        options=project_options,
        index=default_index
    )
    st.session_state["active_project_id"] = project_mapping[selected_label]
    active_project_id = project_mapping[selected_label]
else:
    st.sidebar.info("💡 Create a restaurant project in the **Question Engine** to start.")
    st.session_state["active_project_id"] = None
    active_project_id = None

# Load active context object
active_context = None
if active_project_id:
    active_context = storage.get_context(active_project_id)

st.sidebar.divider()
st.sidebar.caption("Context Assembly Framework (CAF)")
st.sidebar.caption("Deterministic Instruction Synthesizer")

# --- Render Selected Page ---

# ==========================================
# PAGE: HOME
# ==========================================
if nav_selection == "Home":
    st.title("🍽️ Restaurant Context Assembly Framework")
    st.caption("A deterministic context engineering tool to build, edit, version, and evaluate prompt instructions.")
    st.divider()
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown(
            """
            ### What is CAF?
            The **Restaurant Context Assembly Framework (CAF)** is a modular prompt construction environment.
            It helps you assemble complex, structured prompt instructions for restaurant campaigns and advertising posters.
            
            ### Core Features
            * **Question Intelligence**: Render smart questionnaires with optional dependencies and required validations.
            * **Context Normalization**: Save questionnaire data into structured, fully editable local JSON contexts.
            * ** deterministic Assembly**: Replace placeholders in prompt templates without randomized AI alterations.
            * **Version Management**: Compare changes line-by-line and roll back to previous versions in one click.
            * **Layout Variants**: Scramble instruction formats and reorder sections without changing the core meaning.
            * **Feedback Logging**: Capture ratings, quality tags, edits, and timers for rigorous quality control.
            
            ### Getting Started
            1. Go to the **Question Engine** page in the sidebar.
            2. Fill out the campaign detail form.
            3. Review and edit the normalized context inside the **Context Builder**.
            4. Compile, customize, and save instructions in the **Instruction Builder**.
            """
        )
    with col2:
        st.info("ℹ️ **Active Project Details**")
        if active_context:
            st.write(f"**Name:** {active_context.data.get('restaurant_name')}")
            st.write(f"**ID:** `{active_context.context_id}`")
            st.write(f"**Cuisine:** {utils.format_list_to_string(active_context.data.get('cuisine', []))}")
            st.write(f"**Created:** `{active_context.created_at}`")
            st.write(f"**Updated:** `{active_context.updated_at}`")
            if active_context.parent_context_id:
                st.write(f"**Parent ID:** `{active_context.parent_context_id}`")
        else:
            st.write("No restaurant project currently selected. Please use the form to generate one.")

# ==========================================
# PAGE: QUESTION ENGINE
# ==========================================
elif nav_selection == "Question Engine":
    st.title("📋 Question Intelligence Engine")
    st.caption("Collect restaurant specifications through a dynamic conditional questionnaire.")
    st.divider()

    # Load questions
    try:
        questions = storage.get_questions()
    except Exception as e:
        st.error(f"❌ Error loading questions.json: {e}")
        st.stop()

    if not questions:
        st.error("No questions found in questions.json. Please seed questions first.")
    else:
        # Check if user wants to pre-populate with current active context for editing/iterations
        use_template = False
        default_ans = {}
        if active_context:
            use_template = st.checkbox("Pre-populate form with active project values?")
            if use_template:
                default_ans = storage.get_answers(active_context.context_id)

        st.markdown("### Campaign Questionnaire")
        answers = q_engine.render_questionnaire(questions, default_answers=default_ans)
        
        # Submit Button
        if st.button("🚀 Submit & Compile Context", type="primary", use_container_width=True):
            is_valid, missing_fields = q_engine.validate_answers(questions, answers)
            if not is_valid:
                st.error("⚠️ Validation failed. Please fill in the following required fields:")
                for f in missing_fields:
                    st.write(f"- {f}")
            else:
                # Build context
                parent_id = active_context.context_id if (active_context and use_template) else None
                new_context = c_builder.build_context(answers, parent_context_id=parent_id)
                
                # Save context & answers
                storage.save_context(new_context)
                storage.save_answers(new_context.context_id, answers)
                
                # Auto-assemble instruction
                try:
                    raw_instruction = i_builder.assemble_instruction(new_context)
                    # Save version 1
                    initial_version = v_control.create_new_version(
                        new_context.context_id, 
                        raw_instruction, 
                        "Initial prompt compilation from questionnaire."
                    )
                    # Save variants
                    var_gen.generate_and_save_variants(initial_version.version_id, new_context)
                except Exception as e:
                    st.error(f"❌ Template Error during assembly: {e}")
                    st.stop()
                
                # Log iteration audit trail
                it_module.log_iteration(
                    context_id=new_context.context_id,
                    action_type="INITIAL_SUBMIT",
                    description=f"Generated new context lineage. Name: {new_context.data.get('restaurant_name')}",
                    parent_context_id=parent_id
                )
                
                # Set as active project
                st.session_state["active_project_id"] = new_context.context_id
                st.success(f"🎉 Restaurant Project '{new_context.data.get('restaurant_name')}' created successfully with Context ID: **{new_context.context_id}**!")
                st.balloons()
                time.sleep(1)
                st.rerun()

# ==========================================
# PAGE: CONTEXT BUILDER
# ==========================================
elif nav_selection == "Context Builder":
    st.title("⚙️ Context Builder")
    st.caption("View and modify the normalized context configuration directly.")
    st.divider()
    
    if not active_context:
        st.warning("⚠️ No active restaurant project selected. Please create one in the **Question Engine** first.")
    else:
        col1, col2 = st.columns([1, 1])
        with col1:
            st.write("### 🔍 Normalized Context JSON")
            context_dict = {
                "context_id": active_context.context_id,
                "created_at": active_context.created_at,
                "updated_at": active_context.updated_at,
                "parent_context_id": active_context.parent_context_id,
                "data": active_context.data
            }
            st.json(context_dict)
            
        with col2:
            questions = storage.get_questions()
            edited_context = c_builder.render_context_editor(active_context, questions)
            
            if edited_context:
                # Update the existing context data
                active_context.data = edited_context.data
                active_context.updated_at = utils.get_current_timestamp()
                
                storage.save_context(active_context)
                storage.save_answers(active_context.context_id, active_context.data)
                
                # Re-assemble instruction and create a new version of the same context
                raw_instruction = i_builder.assemble_instruction(active_context)
                new_ver = v_control.create_new_version(
                    active_context.context_id, 
                    raw_instruction, 
                    "Re-assembled from modified context edits"
                )
                var_gen.generate_and_save_variants(new_ver.version_id, active_context)
                
                # Log iteration audit trail
                it_module.log_iteration(
                    context_id=active_context.context_id,
                    action_type="CONTEXT_EDIT",
                    description=f"Context details edited. Regenerated instruction version {new_ver.version_number}."
                )
                
                st.success(f"✅ Context edits saved successfully! Generated **Version {new_ver.version_number}**.")
                time.sleep(1)
                st.rerun()

# ==========================================
# PAGE: INSTRUCTION BUILDER
# ==========================================
elif nav_selection == "Instruction Builder":
    st.title("📝 Instruction Assembly Engine")
    st.caption("Assemble instructions deterministically from templates, with optional manual overrides.")
    st.divider()
    
    if not active_context:
        st.warning("⚠️ No active restaurant project selected. Please create one in the **Question Engine** first.")
    else:
        versions = storage.get_versions(active_context.context_id)
        if not versions:
            st.error("No instructions found for this project context.")
        else:
            latest_version = versions[-1]
            
            if len(versions) >= 2:
                col_curr, col_prev = st.columns(2)
                with col_curr:
                    st.markdown(f"### 📌 Current Instruction (Version {latest_version.version_number})")
                    st.caption(f"Last updated: **{latest_version.timestamp}** | Description: *{latest_version.change_description}*")
                    st.text_area(
                        "Current Version Prompt Body",
                        value=latest_version.edited_instruction,
                        height=380,
                        disabled=True,
                        key="inst_current_view"
                    )
                with col_prev:
                    prev_version = versions[-2]
                    st.markdown(f"### ↩️ Previous Instruction (Version {prev_version.version_number})")
                    st.caption(f"Created: **{prev_version.timestamp}** | Description: *{prev_version.change_description}*")
                    st.text_area(
                        "Previous Version Prompt Body",
                        value=prev_version.edited_instruction,
                        height=380,
                        disabled=True,
                        key="inst_prev_view"
                    )
            else:
                st.markdown(f"### 📌 Current Instruction (Version {latest_version.version_number})")
                st.caption(f"Last updated: **{latest_version.timestamp}** | Description: *{latest_version.change_description}*")
                st.text_area(
                    "Current Version Prompt Body",
                    value=latest_version.edited_instruction,
                    height=380,
                    disabled=True,
                    key="inst_current_view_single"
                )
            
            st.divider()
            
            st.markdown("### ✏️ Make Manual Adjustments")
            st.caption("Edit the assembled instruction text below to fine-tune layout notes. Changes will be saved as a new version.")
            
            # Form for edit submissions
            with st.form("manual_edit_instruction_form"):
                edited_text = st.text_area(
                    "Editable Instruction Body",
                    value=latest_version.edited_instruction,
                    height=350
                )
                change_desc = st.text_input(
                    "Change Description *",
                    placeholder="Describe what adjustments you made (e.g. bolded CTA, reformatted details)"
                )
                
                submit_edit = st.form_submit_button("💾 Save Adjustment as New Version", use_container_width=True)
                if submit_edit:
                    if not change_desc.strip():
                        st.error("⚠️ Change description is required before saving version updates.")
                    elif edited_text.strip() == latest_version.edited_instruction.strip():
                        st.warning("⚠️ No changes detected in the instruction body.")
                    else:
                        # Save new version
                        new_version = v_control.create_new_version(
                            active_context.context_id,
                            edited_text,
                            f"[Manual Edit] {change_desc}"
                        )
                        # Generate variants for the edited text (or copy order metrics)
                        var_gen.generate_and_save_variants(new_version.version_id, active_context)
                        
                        # Log iteration audit trail
                        it_module.log_iteration(
                            context_id=active_context.context_id,
                            action_type="MANUAL_EDIT",
                            description=f"Saved manual edits to prompt body. Created version {new_version.version_number}."
                        )
                        
                        st.success(f"✅ Saved successfully as **Version {new_version.version_number}**!")
                        time.sleep(1)
                        st.rerun()

# ==========================================
# PAGE: VERSION CONTROL
# ==========================================
elif nav_selection == "Version Control":
    st.title("🕒 Version Control & Historical Comparison")
    st.caption("Browse version timelines, perform line-by-line diffs, and execute rollbacks.")
    st.divider()
    
    if not active_context:
        st.warning("⚠️ No active restaurant project selected.")
    else:
        versions = storage.get_versions(active_context.context_id)
        if not versions:
            st.error("No saved versions found.")
        else:
            # 1. Version History List
            st.markdown("### Version Timeline")
            st.caption("Older versions remain permanently archived. Triggering a rollback copies a previous version as the new HEAD.")
            
            for v in reversed(versions):
                col_ver, col_time, col_desc, col_act = st.columns([1, 2, 4, 2])
                with col_ver:
                    st.write(f"**Version {v.version_number}**")
                with col_time:
                    st.write(f"`{v.timestamp}`")
                with col_desc:
                    st.write(v.change_description)
                with col_act:
                    # Rollback button
                    if st.button(f"↩️ Rollback to v{v.version_number}", key=f"rb_{v.version_number}", use_container_width=True):
                        new_head = v_control.rollback_version(
                            active_context.context_id, 
                            v.version_number, 
                            f"Restored file state to v{v.version_number}."
                        )
                        if new_head:
                            # Save variants
                            var_gen.generate_and_save_variants(new_head.version_id, active_context)
                            # Log iteration
                            it_module.log_iteration(
                                context_id=active_context.context_id,
                                action_type="ROLLBACK",
                                description=f"Executed rollback to restore v{v.version_number}. Created version {new_head.version_number}."
                            )
                            st.success(f"✅ Rolled back successfully! Saved as Version {new_head.version_number}.")
                            time.sleep(1)
                            st.rerun()
                            
            st.divider()
            
            # 2. Version Comparison
            st.markdown("### 🔍 Compare Versions (Diff Viewer)")
            st.caption("Compare the instruction differences between any two version numbers.")
            
            ver_nums = [v.version_number for v in versions]
            
            comp_col1, comp_col2 = st.columns(2)
            with comp_col1:
                v1_sel = st.selectbox("Compare Version A", options=ver_nums, index=0)
            with comp_col2:
                v2_sel = st.selectbox("Compare Version B", options=ver_nums, index=min(1, len(ver_nums)-1))
                
            if st.button("🔎 Execute Line Comparison", use_container_width=True):
                if v1_sel == v2_sel:
                    st.warning("Please choose two different versions to compare.")
                else:
                    diff_output = v_control.compare_instruction_versions(active_context.context_id, v1_sel, v2_sel)
                    
                    st.markdown(f"**Diff Log (Version {v1_sel} vs Version {v2_sel})**")
                    diff_markup = "\n".join(diff_output)
                    st.code(diff_markup, language="diff")

# ==========================================
# PAGE: VARIANT GENERATOR
# ==========================================
elif nav_selection == "Variant Generator":
    st.title("🔀 Structural Variant Generator")
    st.caption("Generate alternate layouts by shuffling section placement without modifying content meaning.")
    st.divider()
    
    if not active_context:
        st.warning("⚠️ No active restaurant project selected.")
    else:
        versions = storage.get_versions(active_context.context_id)
        if not versions:
            st.error("No instructions found to create variants.")
        else:
            latest_version = versions[-1]
            
            # Check for existing variants
            variants = storage.get_variants(latest_version.version_id)
            
            # If variants don't exist for the latest version, let user generate them
            if not variants:
                st.warning("No variants found for the latest version.")
                if st.button("⚡ Generate Variants Now"):
                    variants = var_gen.generate_and_save_variants(latest_version.version_id, active_context)
                    # Log iteration
                    it_module.log_iteration(
                        context_id=active_context.context_id,
                        action_type="GENERATE_VARIANTS",
                        description=f"Generated structural layout variants for Version {latest_version.version_number}."
                    )
                    st.success("Variants created successfully!")
                    time.sleep(0.5)
                    st.rerun()
            else:
                st.markdown(f"### Structural Layouts for Version {latest_version.version_number}")
                st.caption("All variants share the same core values but format section positions differently.")
                
                cols = st.columns(len(variants))
                for idx, (v, col) in enumerate(zip(variants, cols)):
                    with col:
                        st.markdown(f"#### 🏷️ {v.name}")
                        st.text_area(
                            f"Variant {idx+1} Text",
                            value=v.instruction_text,
                            height=450,
                            disabled=True,
                            key=f"var_preview_{v.variant_id}"
                        )

# ==========================================
# PAGE: FEEDBACK
# ==========================================
elif nav_selection == "Feedback":
    st.title("💬 Feedback & Evaluation Log")
    st.caption("Capture user scores, annotations, and formatting evaluation logs.")
    st.divider()
    
    if not active_context:
        st.warning("⚠️ No active restaurant project selected.")
    else:
        versions = storage.get_versions(active_context.context_id)
        if not versions:
            st.error("No compiled instructions to evaluate.")
        else:
            latest_version = versions[-1]
            
            st.markdown(f"### Evaluating Version {latest_version.version_number}")
            st.caption("Enter your score and select error flags. These logs are saved for quality auditing.")
            
            # Time calculation
            start_time = st.session_state.get("feedback_start_time", time.time())
            
            # Form
            with st.form("feedback_entry_form"):
                rating = st.slider("Rating Score (1-5)", min_value=1, max_value=5, value=4)
                selected_tags = st.multiselect("Feedback Assessment Tags", options=config.FEEDBACK_TAGS)
                manual_edits = st.checkbox("Instruction required manual edits?", value=False)
                
                # Calculate version generation cycle
                regen_cycles = len(versions) - 1
                st.write(f"**Regeneration Cycles for this Context:** `{regen_cycles}`")
                
                submit_fb = st.form_submit_button("📨 Save Evaluation Log", use_container_width=True)
                if submit_fb:
                    end_time = time.time()
                    elapsed = round(end_time - start_time, 2)
                    
                    # Save
                    fb_module.log_feedback(
                        context_id=active_context.context_id,
                        version_number=latest_version.version_number,
                        rating=rating,
                        feedback_tags=selected_tags,
                        manual_edits=manual_edits,
                        regeneration_count=regen_cycles,
                        time_taken=elapsed
                    )
                    
                    st.session_state["feedback_start_time"] = time.time() # Reset timer
                    st.success(f"✅ Feedback logged! Time taken: {elapsed} seconds.")
                    time.sleep(1)
                    st.rerun()
            
            # Historical feedback for this context
            st.markdown("### Context Feedback History")
            project_fbs = storage.get_feedback_by_context(active_context.context_id)
            if not project_fbs:
                st.info("No feedback entries captured for this project yet.")
            else:
                for f in reversed(project_fbs):
                    with st.expander(f"⭐ Rating {f.rating}/5 — Version {f.version_number} (Logged: {f.timestamp})"):
                        st.write(f"**Feedback Tags:** {utils.format_list_to_string(f.feedback_tags, 'None')}")
                        st.write(f"**Manual Edits Made:** {'Yes' if f.manual_edits else 'No'}")
                        st.write(f"**Regeneration Cycles:** {f.regeneration_count}")
                        st.write(f"**Evaluation Duration:** {f.time_taken} seconds")

# ==========================================
# PAGE: ITERATION HISTORY
# ==========================================
elif nav_selection == "Iteration History":
    st.title("⛓️ Iteration Control & Lineage Audits")
    st.caption("Trace parent-child context edits and review step-by-step audit logs.")
    st.divider()
    
    if not active_context:
        st.warning("⚠️ No active restaurant project selected.")
    else:
        st.markdown("### Context Lineage Audit Trail")
        st.caption("This history shows the full iteration chain of modifications starting from the initial submit.")
        
        audit_trail = it_module.get_audit_trail_for_lineage(active_context.context_id)
        
        if not audit_trail:
            st.info("No audit logs recorded for this context lineage.")
        else:
            for idx, item in enumerate(audit_trail):
                st.markdown(
                    f"""
                    **Step {idx+1}: {item.action_type}**  
                    *Time:* `{item.timestamp}` | *Context ID:* `{item.context_id}`  
                    {item.description}
                    """
                )
                if item.parent_context_id:
                    st.markdown(f"↳ *Parent Link:* `{item.parent_context_id}`")
                st.divider()

# ==========================================
# PAGE: DASHBOARD
# ==========================================
elif nav_selection == "Dashboard":
    st.title("📊 System Analytics Dashboard")
    st.caption("Global telemetry, prompt building summaries, and quality assessment indices.")
    st.divider()
    
    # Calculate global metrics
    all_contexts_list = storage.get_contexts()
    total_projects = len([c for c in all_contexts_list if c.parent_context_id is None])
    total_contexts = len(all_contexts_list)
    
    all_versions = storage.get_all_versions()
    instructions_generated = len(all_versions)
    
    all_variants = storage.get_all_variants()
    total_variants = len(all_variants)
    
    stats = fb_module.get_feedback_statistics()
    
    # Layout Metrics Cards
    card1, card2, card3 = st.columns(3)
    with card1:
        st.markdown(
            f"""
            <div class='metric-card'>
                <div class='metric-value'>{total_projects}</div>
                <div class='metric-label'>Total Restaurant Projects</div>
            </div>
            """, 
            unsafe_allow_html=True
        )
    with card2:
        st.markdown(
            f"""
            <div class='metric-card'>
                <div class='metric-value'>{instructions_generated}</div>
                <div class='metric-label'>Instructions / Versions Generated</div>
            </div>
            """, 
            unsafe_allow_html=True
        )
    with card3:
        st.markdown(
            f"""
            <div class='metric-card'>
                <div class='metric-value'>{total_variants}</div>
                <div class='metric-label'>Structural Layout Variants</div>
            </div>
            """, 
            unsafe_allow_html=True
        )
        
    st.write("")
    
    card4, card5, card6 = st.columns(3)
    with card4:
        st.markdown(
            f"""
            <div class='metric-card'>
                <div class='metric-value'>{stats['total_count']}</div>
                <div class='metric-label'>Feedback Entries Logged</div>
            </div>
            """, 
            unsafe_allow_html=True
        )
    with card5:
        st.markdown(
            f"""
            <div class='metric-card'>
                <div class='metric-value'>⭐ {stats['average_rating']}/5</div>
                <div class='metric-label'>Average Evaluation Rating</div>
            </div>
            """, 
            unsafe_allow_html=True
        )
    with card6:
        st.markdown(
            f"""
            <div class='metric-card'>
                <div class='metric-value'>{stats['avg_time_taken']}s</div>
                <div class='metric-label'>Avg Evaluation Duration</div>
            </div>
            """, 
            unsafe_allow_html=True
        )

    st.divider()
    
    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown("### 🏷️ Feedback Tag Frequencies")
        if not stats["tag_frequencies"]:
            st.info("No feedback tags recorded yet.")
        else:
            # Render a neat HTML table or progress bars
            for tag, count in sorted(stats["tag_frequencies"].items(), key=lambda x: x[1], reverse=True):
                st.write(f"**{tag}:** {count} occurrences")
                st.progress(min(1.0, count / max(stats["tag_frequencies"].values())))
                
    with col2:
        st.markdown("### ⚡ Global Recent Activity")
        all_iterations = storage.get_all_iterations()
        if not all_iterations:
            st.info("No system activity registered.")
        else:
            # Sort descending
            all_iterations.sort(key=lambda x: (x.timestamp, x.iteration_id), reverse=True)
            for item in all_iterations[:10]:
                st.markdown(
                    f"**{item.action_type}** | *{item.timestamp}*  \n"
                    f"`{item.context_id}`: {item.description}"
                )
                st.divider()
