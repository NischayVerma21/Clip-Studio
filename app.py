
import streamlit as st
import config

from ui.input_panel import render_input_panel
from ui.clip_queue import render_clip_queue

from core.storage import clean_temp_folder, clear_all_clips


# ============================================================
# CLIP STUDIO - MAIN APPLICATION
# ============================================================

st.set_page_config(
    page_title=config.APP_TITLE,
    page_icon=config.APP_ICON,
    layout=config.PAGE_LAYOUT,
)


# ============================================================
# MAIN HEADING
# ============================================================

st.title("🎬 Clip Studio")

st.markdown(
    """
    ### Turn long videos into short clips

    Clip Studio is your local video clipping workspace.

    Download videos, select timestamps, create clips in different
    aspect ratios, generate subtitles, and manage your clip library.
    """
)

st.divider()


# ============================================================
# VIDEO CREATION
# ============================================================

render_input_panel()


# ============================================================
# STORAGE MANAGEMENT
# ============================================================

st.divider()

with st.expander("🗂️ Storage Management", expanded=False):

    st.markdown(
        """
        Manage temporary processing files and your saved clips.

        **These operations affect files stored locally on your Mac.**
        """
    )

    # --------------------------------------------------------
    # CLEAN TEMP FOLDER
    # --------------------------------------------------------

    st.subheader("🧹 Clean Temporary Files")

    st.caption(
        "Delete files inside the temp folder. "
        "Your saved clips and library will remain untouched."
    )

    if st.button(
        "Clean Temp Folder",
        key="clean_temp_button",
        use_container_width=True,
    ):
        st.session_state.show_temp_confirmation = True

    if st.session_state.get("show_temp_confirmation", False):

        st.warning(
            "Are you sure? This will permanently delete "
            "the contents of the temporary folder."
        )

        temp_col1, temp_col2 = st.columns(2)

        with temp_col1:

            if st.button(
                "Confirm Clean",
                key="confirm_temp_clean",
                type="primary",
                use_container_width=True,
            ):

                try:
                    deleted_count = clean_temp_folder()

                    st.session_state.show_temp_confirmation = False

                    st.success(
                        f"Temporary folder cleaned successfully. "
                        f"{deleted_count} item(s) removed."
                    )

                    st.rerun()

                except Exception as e:

                    st.error(
                        f"Failed to clean temporary folder: {e}"
                    )

        with temp_col2:

            if st.button(
                "Cancel",
                key="cancel_temp_clean",
                use_container_width=True,
            ):

                st.session_state.show_temp_confirmation = False

                st.rerun()

    st.divider()


    # --------------------------------------------------------
    # CLEAR ALL CLIPS
    # --------------------------------------------------------

    st.subheader("🗑️ Clear All Clips")

    st.caption(
        "Delete all videos inside the clips folder and remove "
        "all clip records from your library."
    )

    st.warning(
        "⚠️ This action is irreversible. Your clip numbering "
        "counters will remain unchanged."
    )

    if st.button(
        "Clear Clips Folder",
        key="clear_clips_button",
        use_container_width=True,
    ):
        st.session_state.show_clips_confirmation = True

    if st.session_state.get("show_clips_confirmation", False):

        st.error(
            "This will permanently delete ALL saved clips "
            "and clear the clip library."
        )

        st.markdown(
            "Type **DELETE ALL CLIPS** below to confirm."
        )

        confirmation_text = st.text_input(
            "Confirmation",
            key="delete_all_clips_confirmation_text",
            placeholder="DELETE ALL CLIPS",
        )

        clips_col1, clips_col2 = st.columns(2)

        with clips_col1:

            confirm_enabled = (
                confirmation_text == "DELETE ALL CLIPS"
            )

            if st.button(
                "Delete Everything",
                key="confirm_clear_clips",
                type="primary",
                disabled=not confirm_enabled,
                use_container_width=True,
            ):

                try:

                    deleted_count = clear_all_clips()

                    st.session_state.show_clips_confirmation = False
                    st.session_state.delete_all_clips_confirmation_text = ""

                    # Clear clip-related UI state
                    keys_to_remove = [
                        key
                        for key in st.session_state.keys()
                        if key.startswith("description_")
                        or key.startswith("hashtags_")
                        or key.startswith("delete_")
                    ]

                    for key in keys_to_remove:
                        del st.session_state[key]

                    st.success(
                        f"All clips cleared successfully. "
                        f"{deleted_count} item(s) removed."
                    )

                    st.rerun()

                except Exception as e:

                    st.error(
                        f"Failed to clear clips: {e}"
                    )

        with clips_col2:

            if st.button(
                "Cancel",
                key="cancel_clear_clips",
                use_container_width=True,
            ):

                st.session_state.show_clips_confirmation = False
                st.session_state.delete_all_clips_confirmation_text = ""

                st.rerun()


# ============================================================
# VIDEO LIBRARY
# ============================================================

st.divider()

render_clip_queue()


# ============================================================
# APPLICATION INFORMATION
# ============================================================

st.divider()

col1, col2, col3 = st.columns(3)

with col1:

    st.info(
        "📱 **Formats**\n\n"
        "9:16 Vertical and 16:9 Horizontal"
    )

with col2:

    st.info(
        "🎯 **Clipping**\n\n"
        "Select timestamps and create clips"
    )

with col3:

    st.info(
        "📝 **Subtitles**\n\n"
        "Local Hindi and English transcription"
    )


# ============================================================
# CURRENT CONFIGURATION
# ============================================================

with st.expander("⚙️ Current Configuration"):

    st.write(
        "**Whisper Model:**",
        config.WHISPER_MODEL,
    )

    st.write(
        "**Processing Device:**",
        config.WHISPER_DEVICE,
    )

    st.write(
        "**Compute Type:**",
        config.WHISPER_COMPUTE_TYPE,
    )

    st.write(
        "**Default Crop Mode:**",
        config.DEFAULT_CROP_MODE,
    )

    st.write(
        "**Subtitles Enabled by Default:**",
        config.DEFAULT_SUBTITLES_ENABLED,
    )

    st.write(
        "**FFmpeg Path:**",
        str(config.FFMPEG_PATH),
    )


# ============================================================
# FOOTER
# ============================================================

st.success(
    "Clip Studio environment is ready!"
)

st.caption(
    "All processing is designed to run locally on your Mac."
)
